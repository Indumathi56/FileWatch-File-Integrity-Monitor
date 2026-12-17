# FileWatch – File Integrity Monitor

## Project Overview
FileWatch is a beginner-level cybersecurity project developed using Python. It monitors file integrity by generating SHA-256 hash values.

## Objective
To detect file modifications by comparing SHA-256 hash values before and after changes.

## Technologies Used
- Python
- hashlib
- os
- SHA-256 Algorithm
- Visual Studio Code

## Project Structure

FileWatch/
- main.py
- README.md
- test_folder/
  - file1.txt
  - file2.txt
  - file3.txt
  - file4.txt
  - file5.txt

## Features
1. Generates SHA-256 hashes for files.
2. Detects file modifications.
3. Reads files in binary mode.
4. Handles missing and unreadable files.
5. Processes files in small chunks.

## How to Run

1. Install Python.
2. Open the project folder in VS Code.
3. Open the terminal.
4. Execute:

python main.py

## Testing
- Generated hashes for five sample files.
- Modified one character in a file.
- Observed a different SHA-256 hash.
- Verified unchanged files retained their hashes.
- Tested missing-file error handling.

## Legal and Ethical Notes
This project is intended only for educational purposes.

Use it only on files you own or have permission to access. Do not use it to monitor files without authorization.

## Conclusion
FileWatch demonstrates how SHA-256 hashing can help identify unauthorized file modifications and maintain file integrity.




## Week 2 – File Change Detection

### New Features
- Recursive folder scanning using os.walk()
- SHA-256 file hashing
- Baseline storage using JSON
- Detection of added files
- Detection of modified files
- Detection of deleted files

### Testing
The project includes 5 automated test cases using pytest.

Run tests using:

```bash
python -m pytest -v
```

All 5 test cases passed successfully.


## Week 3 – Continuous Monitoring and Alerts

### New Features
- Continuous file monitoring using periodic scans.
- Real-time alerts when files are added, modified, or deleted.
- Timestamp-based logging using `filewatch.log`.
- Ignore rules for temporary files (`*.tmp`) and unwanted folders.
- Error handling for missing and inaccessible files.
- Graceful shutdown using `Ctrl + C`.

### Configuration
The `config.json` file contains:
- `watch_folder` – Folder to monitor.
- `scan_interval` – Time interval between scans.
- `ignore_patterns` – Files and folders to exclude.

### How to Run

**1. Save the baseline**
```bash
python main.py baseline
```

**2. Check file changes**
```bash
python main.py check
```

**3. Start continuous monitoring**
```bash
python main.py watch
```

**4. Run tests**
```bash
pytest -v
```

### Testing
- Verified file modification detection.
- Tested temporary file exclusion.
- Verified timestamp logging.
- Tested continuous monitoring and graceful shutdown.
- All 5 existing tests passed.

### Technologies Used
Python, SHA-256, hashlib, os, JSON, Logging, fnmatch, pytest.

week 4
## Streamlit Dashboard

FileWatch includes a Streamlit dashboard for monitoring file integrity events.

### Dashboard Features
- Overview of file activity.
- Added, modified, and deleted file statistics.
- Event history and search filters.
- File integrity report.
- HTML report export.
- Visual representation of file changes.

### Requirements
- Python 3
- Streamlit
- Pandas
- Plotly

### Installation

```bash
pip install streamlit pandas plotly
```

### Run the Dashboard

```bash
streamlit run dashboard.py
```

The dashboard opens in your web browser.

### Testing

Run the test suite using:

```bash
pytest
```

**Test Result:** 5 tests passed successfully.

