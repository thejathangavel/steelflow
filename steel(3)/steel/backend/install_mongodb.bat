@echo off
REM MongoDB Migration - Installation Script for Windows
REM Run this script to install all dependencies

echo ================================================================================
echo SteelFlow MongoDB Migration - Installation Script
echo ================================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/4] Python detected
python --version
echo.

REM Check if pip is installed
pip --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: pip is not installed
    echo Please install pip
    pause
    exit /b 1
)

echo [2/4] pip detected
pip --version
echo.

REM Install dependencies
echo [3/4] Installing Python dependencies...
echo This may take a few minutes...
echo.
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ERROR: Failed to install dependencies
    echo Please check the error messages above
    pause
    exit /b 1
)

echo.
echo [4/4] Checking MongoDB installation...
echo.

REM Check if MongoDB is installed
mongosh --version >nul 2>&1
if errorlevel 1 (
    echo WARNING: MongoDB is not installed or not in PATH
    echo.
    echo Please install MongoDB from:
    echo https://www.mongodb.com/try/download/community
    echo.
    echo Or use MongoDB Atlas (cloud):
    echo https://www.mongodb.com/cloud/atlas
    echo.
) else (
    echo MongoDB detected:
    mongosh --version
    echo.
)

echo ================================================================================
echo Installation Complete!
echo ================================================================================
echo.
echo Next Steps:
echo 1. Install MongoDB if not already installed
echo 2. Create .env file with MongoDB connection string
echo 3. Run: python -m uvicorn app.main:app --reload
echo.
echo For detailed instructions, see: MONGODB_QUICKSTART.md
echo ================================================================================
echo.
pause
