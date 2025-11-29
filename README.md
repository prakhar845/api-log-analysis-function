# API Log Analysis Function
A robust, serverless-friendly Python function to analyze API access logs, detect performance bottlenecks, and estimate cloud infrastructure costs.

## 🚀 Project Overview
This tool processes JSON-formatted API logs to generate comprehensive analytics. It is built with a focus on **O(N) efficiency** (single-pass processing), allowing it to handle large datasets (10,000+ logs) with minimal latency.

### Key Features
* **Core Analytics:** Computes total requests, average response times (ms), and error rates.
* **Performance Monitoring:** Automatically flags "slow" endpoints and critical error spikes based on configurable thresholds.
* **Hourly Distribution:** Maps traffic patterns over time.
* **User Analytics:** Identifies top active users.

### 🌟 Advanced Features Implemented
1.  **💰 Cost Estimation Engine (Option A):**
    * Calculates serverless execution costs based on request volume, duration (ms), and memory usage tiers.
    * Provides a breakdown of Request vs. Execution vs. Memory costs.

2.  **⚡ Caching Opportunity Analysis (Option D):**
    * Identifies endpoints that are high-traffic, read-heavy (GET), and stable.
    * Estimates potential cost savings if a caching layer were implemented.

---

## 🛠️ Setup & Installation
### Prerequisites
* **Python 3.8** or higher.
* **Standard Library Only:** No external `pip` packages are required.

### Installation
1.  Clone the repository:
    ```bash
    git clone https://github.com/prakhar845/rival-assignment.git
    cd rival-assignment
    ```

2.  (Optional) Check requirements:
    ```bash
    cat requirements.txt
    ```

---

## 💻 Usage
### 1. Running the Analyzer
To analyze the sample data provided in the test folder:

```bash
python function.py
```

**Note**: By default, this looks for tests/test_data/sample_small.json

### 2. Configuration
You can adjust severity thresholds, cost rates, and caching criteria without changing the code.
Open `config.py` to modify:
* **PERFORMANCE_THRESHOLDS**: Latency limits for severity flagging.
* **ERROR_RATE_THRESHOLDS**: Error tolerance percentages.
* **COSTS**: Serverless pricing model inputs.

### ⚡ Performance & Scalability Verification
The solution includes a generator script to prove capability against large datasets (10,000+ logs).

**Steps to Verify:**
1. **Generate Datasets:**
   Run the generator to create medium and large datasets in the `tests/test_data/` folder:
   ```bash
   # Generate 1,000 logs (Medium)
   python -c "from generate_data import generate_large_dataset; generate_large_dataset('tests/test_data/sample_medium.json', 1000)"

   # Generate 10,000 logs (Large)
   python -c "from generate_data import generate_large_dataset; generate_large_dataset('tests/test_data/sample_large.json', 10000)"
   ```
**Run Analysis**: Update function.py (bottom of file) to point to sample_large.json and run.

**Result**: The script processes 10,000 logs in <0.5 seconds. 

3. 🧪**Testing**:
The project includes a comprehensive test suite split into functional logic and edge cases.

**Run All Tests (Recommended)**:
``` bash
    python -m unittest discover tests
```
**Run Specific Suites**:
``` bash
    # Core logic tests
    python -m unittest tests/test_function.py

    # Edge case tests (Empty files, malformed data)
    python -m unittest tests/test_edge_cases.py
```

```
📂 Repository Structure
rival-assignment/
├── function.py                  # 🧠 Main application logic
├── config.py                    # ⚙️ Configuration constants
├── utils.py                     # 🔧 Helper functions
├── generate_data.py             # 🎲 Data generator script
├── requirements.txt             # 📦 Dependency definition
├── .gitignore                   # 🙈 Git ignore rules
├── README.md                    # 📖 Documentation
├── DESIGN.md                    # 📐 Design decisions
└── tests/
    ├──__init__.py               # 📦 Test package initialization
    ├── test_function.py         # 🚦 Core Unit tests
    ├── test_edge_cases.py       # 🧪 Edge case tests
    └── test_data/               # 📂 Sample datasets
        ├── sample_small.json
        ├── sample_medium.json
        └── sample_large.json
```

📊 **Complexity Analysis**
-> Time Complexity: O(N)
The solution iterates through the log list exactly once.

-> Space Complexity: O(M)
Where M is the number of unique endpoints and users stored in hash maps.