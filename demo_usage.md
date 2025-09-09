# Demo Usage Examples

## Setup

The setup scripts support flexible conda environment configuration:

```bash
# Use specific environment (recommended)
./setup.sh my-env-name

# Use environment variable
CONDA_ENV_NAME=my-env-name ./setup.sh

# Note: 'your-env-name' is just a placeholder - specify your actual environment
```

## Basic Usage (Browser closes automatically)
```bash
python ui_test_cli.py examples/example_test.txt
```

## Keep Browser Open for Inspection
```bash
python ui_test_cli.py examples/example_test.txt --keep-open
```
- Browser stays open after test completion
- Press Ctrl+C to close the browser when done
- Perfect for debugging and inspecting results

## Headless Mode (No visible browser)
```bash
python ui_test_cli.py examples/example_test.txt --headless
```

## Headless + Keep Open (For CI/CD)
```bash
python ui_test_cli.py examples/example_test.txt --headless --keep-open
```

## Available Test Files
- `examples/example_test.txt` - Google search test
- `examples/wikipedia_test.txt` - Wikipedia test (CAPTCHA-free)
- `examples/google_with_captcha_handling.txt` - Google test with CAPTCHA handling
- See `examples/README.md` for full list

## Creating Your Own Tests
Create a `.txt` file with one test step per line:
```
Open up www.example.com
Enter username in the username field
Enter password in the password field
Click the login button
```
