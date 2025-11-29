import json
import random
from datetime import datetime, timedelta

def generate_large_dataset(filename="sample_large.json", count=10000):
    endpoints = ["/api/users", "/api/payments", "/api/reports", "/api/search", "/api/auth"]
    methods = ["GET", "POST", "PUT", "DELETE"]
    users = [f"user_{i}" for i in range(100)]
    
    logs = []
    base_time = datetime(2025, 1, 15, 10, 0, 0)
    
    for i in range(count):
        dt = base_time + timedelta(seconds=i)
        ep = random.choice(endpoints)
        duration = random.randint(50, 2000)
        status = 500 if random.random() < 0.05 else 200
        
        log = {
            "timestamp": dt.isoformat() + "Z",
            "endpoint": ep,
            "method": "GET" if random.random() > 0.3 else random.choice(methods),
            "response_time_ms": duration,
            "status_code": status,
            "user_id": random.choice(users),
            "request_size_bytes": random.randint(100, 2000),
            "response_size_bytes": random.randint(500, 50000)
        }
        logs.append(log)
        
    with open(filename, 'w') as f:
        json.dump(logs, f)
    print(f"Generated {count} logs in {filename}")

if __name__ == "__main__":
    generate_large_dataset()