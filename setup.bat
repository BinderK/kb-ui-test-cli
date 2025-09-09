@echo off
REM UI Test CLI Setup Script for Windows

echo 🚀 Setting up UI Test CLI...

REM Get conda environment name from parameter or environment variable
if "%1"=="" (
    if defined CONDA_ENV_NAME (
        set CONDA_ENV=%CONDA_ENV_NAME%
    ) else (
        set CONDA_ENV=your-env-name
    )
) else (
    set CONDA_ENV=%1
)

REM Check if conda is available
conda --version >nul 2>&1
if not errorlevel 1 (
    echo 🐍 Conda detected. Activating %CONDA_ENV% environment...
    
    REM Check if the environment exists
    conda env list | findstr /C:"%CONDA_ENV% " >nul 2>&1
    if not errorlevel 1 (
        call conda activate %CONDA_ENV%
        echo ✅ Activated %CONDA_ENV% environment
    ) else (
        echo ⚠️  Environment '%CONDA_ENV%' not found. Available environments:
        conda env list
        echo.
        echo Please specify a valid environment name:
        echo   setup.bat your-actual-env-name
        echo   or set CONDA_ENV_NAME=your-actual-env-name
        echo.
        echo Note: 'your-env-name' is just a placeholder. Use your actual environment name.
        pause
        exit /b 1
    )
) else (
    REM Check if Python is installed
    python --version >nul 2>&1
    if errorlevel 1 (
        echo ❌ Python is required but not installed.
        echo Please install Python from https://python.org
        pause
        exit /b 1
    )
    echo ✅ Python detected
)

REM Check if pip is installed
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip is required but not installed.
    pause
    exit /b 1
)

echo ✅ Python and pip are available

REM Install Python dependencies
echo 📦 Installing Python dependencies...
pip install -r requirements.txt

REM Install Playwright browsers
echo 🌐 Installing Playwright browsers...
playwright install

REM Create .env file if it doesn't exist
if not exist .env (
    echo 🔑 Creating .env file from template...
    copy env.example .env
    echo ⚠️  Please edit .env file and add your OpenAI API key
    echo    Get your API key from: https://platform.openai.com/api-keys
) else (
    echo ✅ .env file already exists
)

echo.
echo 🎉 Setup complete!
echo.
echo Next steps:
echo 1. Edit .env file and add your OpenAI API key
echo 2. Run a test: python ui_test_cli.py examples/example_test.txt
echo 3. See all options: python ui_test_cli.py --help
echo 4. Source code is now organized in src/ui_test_cli/
echo.
echo 📚 Read README.md for detailed usage instructions
echo 📁 Check examples/ folder for test examples
echo 📖 See docs/ folder for developer documentation
echo.
echo 💡 Usage: setup.bat [environment-name]
echo    or set CONDA_ENV_NAME=your-actual-env-name
echo    Note: 'your-env-name' is just a placeholder
pause
