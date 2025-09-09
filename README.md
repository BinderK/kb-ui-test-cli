# UI Test CLI Tool

A command-line tool for executing UI tests using natural language descriptions. This tool uses OpenAI's API to interpret natural language test steps and Playwright for browser automation.

## Features

- **Natural Language Test Steps**: Write tests in plain English
- **Multi-Browser Support**: Works with Chrome, Firefox, and Safari (Chrome-focused)
- **OpenAI Integration**: Uses GPT to parse test steps into actionable commands
- **Playwright Automation**: Reliable browser automation with element detection
- **Visual Execution**: See the browser during test execution (non-headless by default)
- **Browser Inspection**: Keep browser open after tests to inspect results
- **Test Recording & Replay**: Record test executions and replay them with exact selectors
- **Fast Replay**: Replay tests without API calls using captured element selectors
- **Modular Architecture**: Clean, maintainable code structure with separate modules

## Architecture

The tool has been refactored into a clean modular structure with organized source code:

### Source Code Structure
```
src/
└── ui_test_cli/
    ├── __init__.py           # Package initialization
    ├── test_parser.py        # OpenAI API integration and natural language parsing
    ├── element_finder.py     # Element detection strategies
    ├── verification.py       # Element verification and page state assertions
    ├── browser_manager.py    # Browser lifecycle and operations
    ├── action_executor.py    # Action execution
    ├── cli.py                # Main orchestrator and CLI interface
    └── recording/            # Recording and replay system
        ├── __init__.py       # Recording package initialization
        ├── recorder.py       # TestRecorder class
        ├── loader.py         # RecordingLoader class
        └── storage.py        # RecordingStorage class
```

### Project Structure
```
kb-ui-test-cli/
├── src/                      # Source code directory
│   └── ui_test_cli/         # Main package
├── examples/                 # Test example files
├── recordings/               # Recorded test files (JSON format)
│   ├── index.json           # Recording metadata index
│   └── *.json               # Individual recording files
├── ui_test_cli.py           # Main entry point script
├── requirements.txt         # Python dependencies
├── setup.sh / setup.bat     # Setup scripts
├── README.md               # This file
└── ...                     # Other config and docs
```

See `docs/MODULAR_STRUCTURE.md` for detailed documentation of the architecture.

## Installation

### Quick Setup (Recommended)

**Linux/macOS:**
```bash
# Use default environment (your-env-name)
./setup.sh

# Use specific environment
./setup.sh my-env-name

# Use environment variable
CONDA_ENV_NAME=my-env-name ./setup.sh
```

**Windows:**
```cmd
REM Use default environment (your-env-name)
setup.bat

REM Use specific environment
setup.bat my-env-name

REM Use environment variable
set CONDA_ENV_NAME=my-env-name
setup.bat
```

**Note:** The setup scripts will automatically detect and activate your conda environment. You can specify the environment name as a parameter or set the `CONDA_ENV_NAME` environment variable. The default `your-env-name` is a placeholder - you should specify your actual environment name.

### Manual Setup

1. **Clone or download this repository**

2. **Activate your conda environment** (if using conda):
   ```bash
   conda activate your-actual-env-name
   ```

3. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Playwright browsers**:
   ```bash
   playwright install
   ```

5. **Set up OpenAI API key**:
   - Copy `env.example` to `.env`
   - Add your OpenAI API key to the `.env` file:
     ```
     OPENAI_API_KEY=your_openai_api_key_here
     ```
   - **Important**: Never commit the `.env` file to git (it's already in `.gitignore`)

## Usage

### Basic Usage

```bash
# Run tests from a file
python ui_test_cli.py run examples/example_test.txt

# Record test execution for later replay
python ui_test_cli.py run examples/example_test.txt --record

# Replay a recorded test
python ui_test_cli.py replay test_1757448998_2025-09-09_16-16-48json.json

# List all available recordings
python ui_test_cli.py list-recordings
```

### Command Line Options

#### Run Command
- `--headless`: Run browser in headless mode (no visible browser window)
- `--keep-open`: Keep browser open after test completion for inspection
- `--record`: Record the test execution for later replay

```bash
# Run in headless mode
python ui_test_cli.py run examples/example_test.txt --headless

# Keep browser open after completion
python ui_test_cli.py run examples/example_test.txt --keep-open

# Record test execution
python ui_test_cli.py run examples/example_test.txt --record

# Combine options
python ui_test_cli.py run examples/example_test.txt --record --keep-open
```

#### Replay Command
- `--keep-open`: Keep browser open after replay completion for inspection

```bash
# Replay a recorded test
python ui_test_cli.py replay test_file.json

# Replay with browser kept open
python ui_test_cli.py replay test_file.json --keep-open
```

#### List Recordings Command
```bash
# List all available recordings
python ui_test_cli.py list-recordings
```

### Writing Test Files

Create a text file with one test step per line. Comments start with `#` and are ignored.

**Example test file (`examples/my_test.txt`)**:
```
# Login test
Open up www.example.com
Click on the login button
Enter myusername in the username field
Enter mypassword in the password field
Click the submit button
```

## Recording & Replay System

The tool includes a powerful recording and replay system that captures exact element selectors for faster, more reliable test execution.

### Recording Tests

When you run a test with the `--record` flag, the tool captures:
- **Exact Element Selectors**: The precise CSS selectors that worked
- **Action Timing**: Original timing between actions
- **Success/Failure Status**: Whether each action succeeded
- **Metadata**: Test name, duration, browser info, action count

```bash
# Record a test execution
python ui_test_cli.py run examples/example_test.txt --record
```

### Replaying Tests

Replay recorded tests without API calls or element finding:
- **Faster Execution**: No OpenAI API calls needed
- **More Reliable**: Uses exact selectors that worked before
- **Offline Capable**: No internet connection required
- **Fallback Support**: Falls back to element finding if exact selector fails

```bash
# Replay a recorded test
python ui_test_cli.py replay test_1757448998_2025-09-09_16-16-48json.json

# List all recordings
python ui_test_cli.py list-recordings
```

### Recording Data Format

Recordings are stored as JSON files with the following structure:

```json
{
  "metadata": {
    "name": "test_1757448998",
    "created": "2025-09-09T16:16:48.425034",
    "duration": 10.34,
    "browser": "chromium",
    "headless": false,
    "action_count": 7
  },
  "actions": [
    {
      "id": 1,
      "timestamp": 1.52,
      "action": "click",
      "target": "search box",
      "exact_selector": "input[name='q']",
      "success": true
    }
  ]
}
```

### Benefits of Recording & Replay

- **Performance**: Replay is much faster (no API calls, no element finding)
- **Reliability**: Uses exact selectors that worked before
- **Debugging**: See exactly what actions were performed
- **Regression Testing**: Replay tests to verify fixes
- **Offline Execution**: No internet required for replay
- **Sharing**: Share test recordings with team members

## Supported Actions

The tool can interpret various natural language commands:

### Navigation
- "Open up www.example.com"
- "Go to https://example.com"
- "Navigate to example.com"

### Clicking
- "Click the login button"
- "Click on submit"
- "Press the search button"
- "Tap on menu"

### Typing
- "Enter testuser as username"
- "Type password123 in the password field"
- "Fill in the email field with test@example.com"

### Form Elements
- "Select option from dropdown"
- "Check the terms checkbox"
- "Uncheck the newsletter option"

### Waiting
- "Wait 3 seconds"
- "Pause for 2 seconds"

### CAPTCHA Handling
- "Handle CAPTCHA if present"
- "Wait for CAPTCHA to be solved"

### Verification & Assertions
- "Verify the login button is visible"
- "Verify the welcome message contains 'Welcome'"
- "Assert the URL contains /dashboard"
- "Assert the page title contains 'Dashboard'"
- "Assert text present 'Success'"
- "Assert element visible 'search results'"

## Element Detection

The tool uses multiple strategies to find elements:

1. **Text content**: "Click the login button"
2. **Placeholder text**: "Enter username" (finds input with placeholder="username")
3. **ID attributes**: "Click submit" (finds element with id="submit")
4. **Aria labels**: "Click menu" (finds element with aria-label containing "menu")
5. **CSS selectors**: Direct CSS selector matching

## Error Handling

- Tests stop on the first error with a clear error message
- Browser is automatically closed even if tests fail
- Detailed error reporting for debugging

## CAPTCHA Handling

Some websites (like Google) show CAPTCHAs when they detect automated testing. The tool provides several solutions:

### Option 1: Handle CAPTCHA Manually
```txt
Open up www.google.com
Type "test" in the search box
Press Enter to search
Handle CAPTCHA if present
Assert the URL contains /search
```

### Option 2: Use CAPTCHA-Free Sites
Test with websites that don't typically show CAPTCHAs:
- Wikipedia (www.wikipedia.org)
- GitHub (www.github.com)
- Stack Overflow (www.stackoverflow.com)
- Your own applications

### Option 3: Use Headless Mode
Some CAPTCHAs are less likely to appear in headless mode:
```bash
python ui_test_cli.py test.txt --headless
```

## Requirements

- Python 3.7+
- OpenAI API key
- Internet connection for OpenAI API calls
- Supported browsers: Chrome, Firefox, Safari

## Example Test Scenarios

### Google Search Test
```bash
# Run the test
python ui_test_cli.py run examples/google_test.txt

# Record the test for later replay
python ui_test_cli.py run examples/google_test.txt --record
```

**Test file content (`examples/google_test.txt`)**:
```
Open up www.google.com
Type "Playwright automation testing" in the search box
Press Enter to search
Wait 3 seconds
```

### Wikipedia Test (CAPTCHA-free)
```bash
# Run the test
python ui_test_cli.py run examples/wikipedia_test.txt

# Record and replay
python ui_test_cli.py run examples/wikipedia_test.txt --record
python ui_test_cli.py replay test_1757448998_2025-09-09_16-16-48json.json
```

**Test file content (`examples/wikipedia_test.txt`)**:
```
Open up www.wikipedia.org
Verify the Wikipedia logo is visible
Click on the search box
Type "Playwright automation" in the search box
Press Enter to search
Assert the URL contains /wiki
Wait 2 seconds
```

### Google Test with CAPTCHA Handling
```bash
# Run the test
python ui_test_cli.py run examples/google_captcha_test.txt
```

**Test file content (`examples/google_captcha_test.txt`)**:
```
Open up www.google.com
Verify the Google logo is visible
Type "test search" in the search box
Press Enter to search
Handle CAPTCHA if present
Assert the URL contains /search
Wait 3 seconds
```

### Form Filling
```bash
# Run the test
python ui_test_cli.py run examples/form_test.txt
```

**Test file content (`examples/form_test.txt`)**:
```
Open up www.contact.example.com
Enter John Doe in the name field
Enter john@example.com in the email field
Select "General Inquiry" from the subject dropdown
Type "Hello, I have a question" in the message box
Check the newsletter subscription checkbox
Click the send button
```

## Troubleshooting

1. **"OPENAI_API_KEY not set"**: Make sure you've created a `.env` file with your OpenAI API key
2. **"Could not find element"**: The tool couldn't locate the specified element. Try being more specific in your test step
3. **Browser issues**: Make sure Playwright browsers are installed with `playwright install`
4. **API errors**: Check your OpenAI API key and account status
5. **CAPTCHA issues**: Some sites like Google show CAPTCHAs for automated tests. Use `"Handle CAPTCHA if present"` or test with sites that don't have CAPTCHAs
6. **Element detection failures**: Try different phrasings or use more specific element descriptions
7. **Environment issues**: Make sure you're using the correct conda environment (`conda activate your-actual-env-name`)
8. **Import errors**: Ensure all dependencies are installed in the active environment
9. **Recording file not found**: Make sure the recording file exists in the `recordings/` directory
10. **Replay failures**: If exact selectors fail, the tool will fall back to element finding. Check if the page structure has changed
11. **Recording issues**: Ensure the `recordings/` directory exists and is writable

## Security

**🔐 Important Security Notes:**

- Never commit API keys or secrets to git
- The `.env` file is already in `.gitignore`
- Use the provided `env.example` as a template
- See `docs/SECURITY.md` for detailed security guidelines

## Contributing

Feel free to extend the tool with additional actions or improve the natural language parsing!

## License

This project is open source. Please ensure you follow security best practices when using API keys.
