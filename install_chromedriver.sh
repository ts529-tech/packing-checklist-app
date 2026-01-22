#!/bin/bash

# ChromeDriver Installation Script
# This script helps install ChromeDriver for browser testing

echo "🚀 ChromeDriver Installation Helper"
echo "=================================="

# Detect OS
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macOS"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="Linux"
elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    OS="Windows"
else
    OS="Unknown"
fi

echo "📱 Detected OS: $OS"

# Check if Chrome is installed
if command -v google-chrome &> /dev/null || command -v "Google Chrome" &> /dev/null || command -v chromium &> /dev/null; then
    echo "✅ Chrome/Chromium detected"
else
    echo "❌ Chrome/Chromium not found. Please install Chrome first."
    exit 1
fi

# Check if ChromeDriver is already installed
if command -v chromedriver &> /dev/null; then
    echo "✅ ChromeDriver already installed at: $(which chromedriver)"
    echo "📋 Version: $(chromedriver --version)"
    exit 0
fi

echo "⚠️  ChromeDriver not found. Installing..."

# Installation based on OS
case $OS in
    "macOS")
        if command -v brew &> /dev/null; then
            echo "📦 Installing via Homebrew..."
            brew install chromedriver
            echo "✅ ChromeDriver installed via Homebrew"
        else
            echo "❌ Homebrew not found."
            echo "💡 Please install Homebrew first: /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
            echo "💡 Or manually download ChromeDriver from: https://chromedriver.chromium.org/"
        fi
        ;;
    
    "Linux")
        if command -v apt-get &> /dev/null; then
            echo "📦 Installing via apt-get..."
            sudo apt-get update
            sudo apt-get install -y chromium-chromedriver
            echo "✅ ChromeDriver installed via apt-get"
        elif command -v yum &> /dev/null; then
            echo "📦 Installing via yum..."
            sudo yum install -y chromedriver
            echo "✅ ChromeDriver installed via yum"
        else
            echo "❌ Package manager not found."
            echo "💡 Please manually download ChromeDriver from: https://chromedriver.chromium.org/"
        fi
        ;;
    
    "Windows")
        if command -v choco &> /dev/null; then
            echo "📦 Installing via Chocolatey..."
            choco install chromedriver
            echo "✅ ChromeDriver installed via Chocolatey"
        else
            echo "❌ Chocolatey not found."
            echo "💡 Please install Chocolatey first: https://chocolatey.org/install"
            echo "💡 Or manually download ChromeDriver from: https://chromedriver.chromium.org/"
        fi
        ;;
    
    *)
        echo "❌ Unsupported OS: $OS"
        echo "💡 Please manually download ChromeDriver from: https://chromedriver.chromium.org/"
        exit 1
        ;;
esac

# Verify installation
if command -v chromedriver &> /dev/null; then
    echo ""
    echo "🎉 ChromeDriver installation successful!"
    echo "📍 Location: $(which chromedriver)"
    echo "📋 Version: $(chromedriver --version)"
    echo ""
    echo "🧪 You can now run the browser tests:"
    echo "   python3 test_browser_comprehensive.py"
else
    echo ""
    echo "❌ ChromeDriver installation failed."
    echo "💡 Manual installation steps:"
    echo "   1. Go to https://chromedriver.chromium.org/"
    echo "   2. Download ChromeDriver for your Chrome version"
    echo "   3. Extract and place in PATH (e.g., /usr/local/bin/)"
    echo "   4. Make executable: chmod +x chromedriver"
fi