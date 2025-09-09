# Test Examples

This folder contains example test files demonstrating different features of the UI Test CLI tool.

## Available Examples

### `example_test.txt`
Simple Google search test - demonstrates basic navigation, typing, and searching.

### `wikipedia_test.txt`
Wikipedia test - demonstrates testing with CAPTCHA-free sites for reliable automation.

### `google_with_captcha_handling.txt`
Google test with CAPTCHA handling - demonstrates how to handle CAPTCHAs that may appear during automated testing.

## Usage

Run any example test:

```bash
# From the project root
python ui_test_cli.py run examples/example_test.txt

# With browser kept open for inspection
python ui_test_cli.py run examples/wikipedia_test.txt --keep-open

# In headless mode
python ui_test_cli.py run examples/google_with_captcha_handling.txt --headless

# Record test execution for later replay
python ui_test_cli.py run examples/example_test.txt --record

# Replay a recorded test
python ui_test_cli.py replay test_1757448998_2025-09-09_16-16-48json.json

# List all available recordings
python ui_test_cli.py list-recordings
```

## Creating Your Own Tests

1. Create a new `.txt` file in this folder
2. Write test steps in natural language (one per line)
3. Use comments with `#` for documentation
4. Run with: `python ui_test_cli.py run examples/your_test.txt`
5. Record for replay: `python ui_test_cli.py run examples/your_test.txt --record`

## Test Step Examples

```txt
# Navigation
Open up www.example.com

# Interaction
Click the login button
Type "username" in the username field
Press Enter to submit

# Verification
Verify the welcome message is visible
Assert the URL contains /dashboard
Assert text present "Success"

# CAPTCHA Handling
Handle CAPTCHA if present

# Waiting
Wait 3 seconds
```
