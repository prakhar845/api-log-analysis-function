# Severity Thresholds (ms)
PERFORMANCE_THRESHOLDS = {
    "medium": 500,
    "high": 1000,
    "critical": 2000
}

# Error Rate Thresholds (%)
ERROR_RATE_THRESHOLDS = {
    "medium": 5.0,
    "high": 10.0,
    "critical": 15.0
}

# Cost Constants (Option A)
COSTS = {
    "per_request": 0.0001,
    "per_ms": 0.000002,
    "memory": {
        "tier_1": 0.00001, # 0-1KB
        "tier_2": 0.00005, # 1-10KB
        "tier_3": 0.0001   # 10KB+
    }
}

# Caching Constants (Option D)
CACHING_CRITERIA = {
    "min_requests": 100,      # Min requests to consider for caching
    "min_get_ratio": 0.8,     # Min % of GET requests
    "max_error_rate": 2.0     # Max acceptable error rate %
}