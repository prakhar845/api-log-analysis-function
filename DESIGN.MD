# Design Document

## 1. Advanced Features Selection

### Option A: Cost Estimation Engine
**Why:** In serverless architectures (AWS Lambda, Vercel), cost observability is a top priority for engineering managers.
**Implementation:** - Costs are calculated per request based on execution time (ms) and memory tier (response size).
- Pricing constants are decoupled in `config.py` to allow easy updates as cloud provider pricing changes.

### Option D: Caching Opportunity Analysis
**Why:** Optimizing costs is useless without action items. Caching is the highest ROI optimization for read-heavy APIs.
**Implementation:** - The algorithm scans aggregated endpoint stats.
- It filters for "Ideal Candidates": High Volume + High Read Ratio (>80% GET) + Low Error Rate (<2%).
- It projects potential savings based on a configurable cache hit rate.

## 2. Approach & Trade-offs

**Approach:**
I utilized a **single-pass aggregation** algorithm. By iterating through the logs exactly once (O(N)), we calculate sums, counts, min/max, and distributions simultaneously.

**Trade-offs:**
- **Memory vs. Speed:** I chose to load the JSON file into memory (`json.load`) for simplicity and readability using standard libraries. For 10,000 logs (~5MB), this is negligible. However, for 10GB+ datasets, this approach would fail (O(N) memory usage).
- **Library Choice:** I avoided `pandas` to keep the deployment package lightweight and cold-start times low (Serverless best practice).

## 3. Scalability Plan (1 Million+ Logs)

To handle massive scale (1M+ logs), I would refactor the data ingestion layer:
1.  **Streaming:** Switch to a streaming parser (like `ijson`) to process the JSON file line-by-line (NDJSON), reducing memory usage from O(N) to O(1).
2.  **Parallelism:** Use Python's `multiprocessing` to process chunks of logs in parallel if the source data is partitioned (e.g., multiple S3 files).

## 4. Improvements Given More Time

If I had more time, I would improve:
1.  **CLI Interface:** Add `argparse` to allow passing input filenames and output paths via command line flags (e.g., `python function.py --input logs.json --output report.json`).
2.  **Logging:** Replace `print` statements with a proper `logging` configuration for better debugging in production.
3.  **CI/CD:** Add a GitHub Actions workflow to automatically run tests on every push.

## 5. Time Spent

**Total Time:** Approx. 4 hours
- Core Logic & Structure: 1.5 hours
- Advanced Features: 1 hour
- Testing & Scalability Verification: 1 hour
- Documentation & Refactoring: 0.5 hours