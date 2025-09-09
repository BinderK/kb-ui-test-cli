# Modular Structure Documentation

This document describes the modular structure of the UI Test CLI tool.

## File Organization

The original monolithic `ui_test_cli.py` file has been refactored into a clean, organized structure with source code separated into a dedicated `src/` directory:

### Source Code Structure
```
src/
└── ui_test_cli/                    # Main package directory
    ├── __init__.py                 # Package initialization and exports
    ├── test_parser.py              # TestStepParser class
    ├── element_finder.py           # ElementFinder class
    ├── verification.py             # VerificationManager class
    ├── browser_manager.py          # BrowserManager class
    ├── action_executor.py          # ActionExecutor class
    ├── cli.py                      # UITestExecutor class + CLI interface
    └── recording/                  # Recording and replay system
        ├── __init__.py             # Recording package initialization
        ├── recorder.py             # TestRecorder class
        ├── loader.py               # RecordingLoader class
        └── storage.py              # RecordingStorage class
```

### Core Modules

1. **`test_parser.py`** - `TestStepParser` class
   - Handles OpenAI API integration
   - Parses natural language test steps into structured actions
   - Manages API communication and response parsing

2. **`element_finder.py`** - `ElementFinder` class
   - Handles element detection using various selector strategies
   - Provides fallback mechanisms for element finding
   - Manages CSS, XPath, and text-based selectors

3. **`verification.py`** - `VerificationManager` class
   - Handles element verification and page state assertions
   - Manages CAPTCHA detection and handling
   - Provides comprehensive assertion capabilities

4. **`browser_manager.py`** - `BrowserManager` class
   - Manages browser lifecycle (start, stop, cleanup)
   - Handles browser state and page management
   - Provides browser control utilities

5. **`action_executor.py`** - `ActionExecutor` class
   - Executes parsed test actions on the browser page
   - Handles all interaction types (click, type, select, etc.)
   - Manages complex actions like dynamic input field handling

6. **`cli.py`** - `UITestExecutor` class + CLI interface
   - Main orchestrator that coordinates all modules
   - Provides the command-line interface
   - Manages test execution flow
   - Supports recording and replay modes

7. **`recording/`** - Recording and replay system
   - **`recorder.py`** - `TestRecorder` class: Records test actions with exact selectors
   - **`loader.py`** - `RecordingLoader` class: Loads and manages recorded tests
   - **`storage.py`** - `RecordingStorage` class: Handles recording file storage and metadata

8. **`__init__.py`** - Package initialization
   - Makes the directory a Python package
   - Exports all public classes and functions

## Benefits of Modular Structure

### 1. **Separation of Concerns**
- Each class has a single, well-defined responsibility
- Easier to understand and maintain individual components
- Clear boundaries between different functionalities

### 2. **Improved Testability**
- Each module can be unit tested independently
- Mocking dependencies is much easier
- Isolated testing of specific functionality

### 3. **Better Maintainability**
- Changes to one module don't affect others
- Easier to locate and fix bugs
- Simpler to add new features

### 4. **Enhanced Reusability**
- Individual modules can be reused in other projects
- Clear interfaces make integration easier
- Modular design supports composition

### 5. **Easier Debugging**
- Issues can be isolated to specific modules
- Clearer error messages and stack traces
- Better logging and monitoring capabilities

## Project Structure

```
kb-ui-test-cli/
├── src/                          # Source code directory
│   ├── __init__.py              # Package initialization
│   └── ui_test_cli/             # Main package
│       ├── __init__.py          # Package exports
│       ├── test_parser.py       # TestStepParser class
│       ├── element_finder.py    # ElementFinder class
│       ├── verification.py      # VerificationManager class
│       ├── browser_manager.py   # BrowserManager class
│       ├── action_executor.py   # ActionExecutor class
│       ├── cli.py               # UITestExecutor + CLI
│       └── recording/           # Recording and replay system
│           ├── __init__.py      # Recording package initialization
│           ├── recorder.py      # TestRecorder class
│           ├── loader.py        # RecordingLoader class
│           └── storage.py       # RecordingStorage class
├── examples/                     # Test example files
├── recordings/                   # Recorded test files (JSON format)
│   ├── index.json              # Recording metadata index
│   └── *.json                  # Individual recording files
├── ui_test_cli.py               # Main entry point script
├── requirements.txt             # Python dependencies
├── setup.sh / setup.bat         # Setup scripts
├── README.md                    # Main documentation
├── docs/                        # Documentation directory
│   ├── MODULAR_STRUCTURE.md    # This file
│   └── SECURITY.md             # Security guidelines
├── .gitignore                   # Git ignore rules
├── env.example                  # Environment template
└── config.example               # Configuration template
```

## Module Dependencies

```
cli.py (UITestExecutor)
├── test_parser.py (TestStepParser)
├── browser_manager.py (BrowserManager)
├── action_executor.py (ActionExecutor)
│   ├── element_finder.py (ElementFinder)
│   └── verification.py (VerificationManager)
└── recording/ (Recording System)
    ├── recorder.py (TestRecorder)
    ├── loader.py (RecordingLoader)
    └── storage.py (RecordingStorage)
```

## Usage

The refactored code maintains the same external interface with new recording capabilities:

```bash
# Basic test execution
python ui_test_cli.py run examples/example_test.txt
python ui_test_cli.py run examples/wikipedia_test.txt --keep-open

# Recording and replay functionality
python ui_test_cli.py run examples/example_test.txt --record
python ui_test_cli.py replay test_1757448998_2025-09-09_16-16-48json.json
python ui_test_cli.py list-recordings
```

## Migration Notes

- **Backward Compatibility**: The CLI interface remains unchanged
- **No Breaking Changes**: All existing functionality is preserved
- **Performance**: No performance impact from the refactoring
- **Dependencies**: Same external dependencies as before

## Future Enhancements

The modular structure makes it easy to add:

- **New Action Types**: Add to `ActionExecutor`
- **New Selector Strategies**: Extend `ElementFinder`
- **New Verification Methods**: Enhance `VerificationManager`
- **Different Browser Engines**: Extend `BrowserManager`
- **Alternative Parsers**: Replace `TestStepParser` with other NLP services
- **Recording Enhancements**: Add video recording, screenshot capture, or performance metrics
- **Test Data Management**: Extend `RecordingStorage` for test data and fixtures
- **Parallel Execution**: Add support for running multiple tests simultaneously

## Development Guidelines

When working with the modular structure:

1. **Single Responsibility**: Each class should have one clear purpose
2. **Clear Interfaces**: Define clear method signatures and contracts
3. **Error Handling**: Handle errors at the appropriate module level
4. **Documentation**: Document each class and its methods
5. **Testing**: Write unit tests for each module independently
