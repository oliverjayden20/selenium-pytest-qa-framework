# Selenium Pytest QA Automation Framework

Production-style UI automation framework for [Sauce Demo](https://www.saucedemo.com) using Python, Selenium, pytest, and SQLite defect tracking.

## Project Overview

This framework demonstrates:

- Page Object Model separation for UI workflows
- pytest fixtures for browser setup and teardown
- Selenium assertions for URLs, element presence, and visible text
- automatic screenshot capture on test failure
- SQLite defect logging with test name, timestamp, error details, and screenshot path
- reusable utilities for logging and persistence

## Project Structure

```text
.
+-- db/
|   +-- defect_logger.py
+-- pages/
|   +-- base_page.py
|   +-- inventory_page.py
|   +-- login_page.py
+-- tests/
|   +-- conftest.py
|   +-- test_saucedemo.py
+-- utils/
|   +-- logger.py
+-- pytest.ini
+-- requirements.txt
+-- README.md
```

Runtime artifacts are written to:

- `reports/automation.log`
- `reports/screenshots/*.png`
- `db/defects.sqlite3`

## Test Scenarios

| Test | Coverage |
| --- | --- |
| `test_valid_login` | verifies successful login, URL transition, and Products page title |
| `test_invalid_login` | verifies locked-out user error messaging |
| `test_add_item_to_cart` | verifies cart badge updates after adding an item |
| `test_logout` | verifies successful logout returns to the login page |

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Selenium Manager, included with Selenium 4, resolves browser drivers automatically for Chrome, Firefox, and Edge.

## Running Tests

Run the full suite in Chrome:

```powershell
pytest
```

Run headless:

```powershell
pytest --headless
```

Run a specific browser:

```powershell
pytest --browser firefox --headless
pytest --browser edge --headless
```

Run smoke tests only:

```powershell
pytest -m smoke --headless
```

Run visibly with a pause after each browser action:

```powershell
pytest --slowmo 1.5
```

## Example Output

```text
tests/test_saucedemo.py ....                                           [100%]

4 passed in 18.42s
```

If a test fails, the framework automatically:

1. captures a screenshot in `reports/screenshots`
2. writes an error entry to `reports/automation.log`
3. inserts a defect row into `db/defects.sqlite3`

Example query:

```powershell
python -c "import sqlite3; c=sqlite3.connect('db/defects.sqlite3'); print(c.execute('select test_name, created_at, screenshot_path from defects').fetchall())"
```
