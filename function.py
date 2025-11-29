# function.py
import json
import os
from collections import defaultdict, Counter
from typing import List, Dict, Any
import config
from utils import parse_timestamp, validate_log_entry

def calculate_memory_cost(size_bytes: int) -> float:
    """Calculates memory cost based on response size tiers."""
    size_kb = size_bytes / 1024
    if size_kb <= 1:
        return config.COSTS["memory"]["tier_1"]
    elif size_kb <= 10:
        return config.COSTS["memory"]["tier_2"]
    else:
        return config.COSTS["memory"]["tier_3"]

def analyze_api_logs(logs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyzes API logs to generate statistics, detect issues, and estimate costs.
    """
    # 1. Initialization
    stats = {
        "valid_requests": 0,
        "total_response_time": 0,
        "total_errors": 0,
        "earliest_ts": None,
        "latest_ts": None,
        "accumulated_memory_cost": 0.0
    }
    
    # Aggregators
    endpoint_agg = defaultdict(lambda: {
        "count": 0, "total_time": 0, "errors": 0, 
        "min_time": float('inf'), "max_time": float('-inf'),
        "status_codes": Counter(), "methods": Counter()
    })
    
    hourly_counts = Counter()
    user_counts = Counter()
    
    # 2. Main Processing Loop (Single Pass O(N))
    for entry in logs:
        # Validate
        is_valid, _ = validate_log_entry(entry)
        if not is_valid:
            continue
            
        stats["valid_requests"] += 1
        
        # Extract Data
        ts = parse_timestamp(entry['timestamp'])
        endpoint = entry['endpoint']
        method = entry['method']
        resp_time = entry['response_time_ms']
        status = entry['status_code']
        user = entry['user_id']
        res_size = entry['response_size_bytes']
        
        # Update Global Stats
        stats["total_response_time"] += resp_time
        
        # --- Cost Calculation (Per Request) ---
        stats["accumulated_memory_cost"] += calculate_memory_cost(res_size)
        
        is_error = 500 <= status < 600
        if is_error:
            stats["total_errors"] += 1
            
        # Update Time Range
        if stats["earliest_ts"] is None or ts < stats["earliest_ts"]:
            stats["earliest_ts"] = ts
        if stats["latest_ts"] is None or ts > stats["latest_ts"]:
            stats["latest_ts"] = ts
            
        # Update Hourly Distribution
        hour_key = ts.strftime("%H:00")
        hourly_counts[hour_key] += 1
        
        # Update User Stats
        user_counts[user] += 1
        
        # Update Endpoint Stats
        ep = endpoint_agg[endpoint]
        ep["count"] += 1
        ep["total_time"] += resp_time
        ep["min_time"] = min(ep["min_time"], resp_time)
        ep["max_time"] = max(ep["max_time"], resp_time)
        ep["status_codes"][status] += 1
        ep["methods"][method] += 1
        if is_error:
            ep["errors"] += 1

    # Edge Case: No valid logs
    if stats["valid_requests"] == 0:
        return {"error": "No valid log entries found"}

    # 3. Calculations & Output Formatting
    final_output = {
        "summary": {},
        "endpoint_stats": [],
        "performance_issues": [],
        "recommendations": [],
        "hourly_distribution": dict(hourly_counts),
        "top_users_by_requests": [],
        "cost_analysis": {},
        "caching_opportunities": [],
        "total_potential_savings": {} 
    }
    
    # Summary
    avg_time = stats["total_response_time"] / stats["valid_requests"]
    error_rate = (stats["total_errors"] / stats["valid_requests"]) * 100
    
    final_output["summary"] = {
        "total_requests": stats["valid_requests"],
        "time_range": {
            "start": stats["earliest_ts"].isoformat().replace('+00:00', 'Z'),
            "end": stats["latest_ts"].isoformat().replace('+00:00', 'Z')
        },
        "avg_response_time_ms": round(avg_time, 2),
        "error_rate_percentage": round(error_rate, 2)
    }
    
    # Endpoint Stats Processing
    for endpoint, data in endpoint_agg.items():
        ep_avg = data["total_time"] / data["count"]
        ep_error_rate = (data["errors"] / data["count"]) * 100
        
        stat_obj = {
            "endpoint": endpoint,
            "request_count": data["count"],
            "avg_response_time_ms": round(ep_avg, 2),
            "slowest_request_ms": data["max_time"],
            "fastest_request_ms": data["min_time"],
            "error_count": data["errors"],
            "most_common_status": data["status_codes"].most_common(1)[0][0]
        }
        final_output["endpoint_stats"].append(stat_obj)
        
        # Detection Logic: Performance
        severity = None
        if ep_avg > config.PERFORMANCE_THRESHOLDS["critical"]:
            severity = "critical"
        elif ep_avg > config.PERFORMANCE_THRESHOLDS["high"]:
            severity = "high"
        elif ep_avg > config.PERFORMANCE_THRESHOLDS["medium"]:
            severity = "medium"
            
        if severity:
            final_output["performance_issues"].append({
                "type": "slow_endpoint",
                "endpoint": endpoint,
                "avg_response_time_ms": round(ep_avg, 2),
                "threshold_ms": config.PERFORMANCE_THRESHOLDS["medium"],
                "severity": severity
            })
            final_output["recommendations"].append(
                f"Investigate {endpoint} performance (avg {round(ep_avg)}ms)"
            )

        # Detection Logic: Error Rates
        err_severity = None
        if ep_error_rate > config.ERROR_RATE_THRESHOLDS["critical"]:
            err_severity = "critical"
        elif ep_error_rate > config.ERROR_RATE_THRESHOLDS["high"]:
            err_severity = "high"
        elif ep_error_rate > config.ERROR_RATE_THRESHOLDS["medium"]:
            err_severity = "medium"
            
        if err_severity:
            final_output["performance_issues"].append({
                "type": "high_error_rate",
                "endpoint": endpoint,
                "error_rate_percentage": round(ep_error_rate, 2),
                "severity": err_severity
            })
            final_output["recommendations"].append(
                f"Alert: {endpoint} has {round(ep_error_rate, 1)}% error rate"
            )

    # Top Users
    top_users = user_counts.most_common(5)
    final_output["top_users_by_requests"] = [
        {"user_id": u, "request_count": c} for u, c in top_users
    ]

    # --- Advanced Feature: Option D (Caching Analysis) ---
    caching_ops = []
    
    # Accumulators for the summary object
    total_saved_reqs = 0
    total_saved_cost = 0.0
    total_saved_time = 0.0
    
    for endpoint, data in endpoint_agg.items():
        req_count = data["count"]
        get_count = data["methods"].get("GET", 0)
        get_ratio = get_count / req_count if req_count > 0 else 0
        ep_error_rate = (data["errors"] / req_count) * 100 if req_count > 0 else 0
        
        # Check criteria (Uses config values)
        if (req_count >= config.CACHING_CRITERIA["min_requests"] and
            get_ratio >= config.CACHING_CRITERIA["min_get_ratio"] and
            ep_error_rate <= config.CACHING_CRITERIA["max_error_rate"]):
            
            # Assume 80% hit rate
            potential_hits = int(req_count * 0.8) 
            ep_avg_time = data["total_time"] / req_count
            avg_exec_cost = ep_avg_time * config.COSTS["per_ms"]
            
            # Savings calculations
            savings_cost = potential_hits * (config.COSTS["per_request"] + avg_exec_cost)
            savings_time = potential_hits * ep_avg_time
            
            # Add to totals
            total_saved_reqs += potential_hits
            total_saved_cost += savings_cost
            total_saved_time += savings_time
            
            caching_ops.append({
                "endpoint": endpoint,
                "potential_cache_hit_rate": 80,
                "current_requests": req_count,
                "potential_requests_saved": potential_hits,
                "estimated_cost_savings_usd": round(savings_cost, 6)
            })
            
            # UPDATED STRING FORMAT to match prompt exactly
            final_output["recommendations"].append(
                f"Consider caching for {endpoint} ({req_count} requests, 80% cache-hit potential)"
            )
            
    final_output["caching_opportunities"] = caching_ops
    
    final_output["total_potential_savings"] = {
        "requests_eliminated": total_saved_reqs,
        "cost_savings_usd": round(total_saved_cost, 4),
        "performance_improvement_ms": round(total_saved_time, 2) 
    }

    # --- Advanced Feature: Option A (Cost Estimation) ---
    # Moved to end so we can include 'optimization_potential' from caching results
    req_cost = stats["valid_requests"] * config.COSTS["per_request"]
    exec_cost = stats["total_response_time"] * config.COSTS["per_ms"]
    total_mem_cost = stats["accumulated_memory_cost"]
    
    total_cost = req_cost + exec_cost + total_mem_cost
    
    final_output["cost_analysis"] = {
        "total_cost_usd": round(total_cost, 6),
        "cost_breakdown": {
            "request_costs": round(req_cost, 6),
            "execution_costs": round(exec_cost, 6),
            "memory_costs": round(total_mem_cost, 6)
        },
        # Added to match Option A example field
        "optimization_potential_usd": round(total_saved_cost, 4)
    }
    
    return final_output

if __name__ == "__main__":
    try:
        # Default to small sample for quick verification
        file_path = os.path.join("tests", "test_data", "sample_small.json")
        with open(file_path, 'r') as f:
            data = json.load(f)
            result = analyze_api_logs(data)
            print(json.dumps(result, indent=2))
    except FileNotFoundError:
        print(f"File not found: {file_path}")