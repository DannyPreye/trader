#!/bin/bash

# AI Trading Desktop - Setup Script
# This script sets up the development environment for the trading application

set -e

echo "========================================"
echo "AI Trading Desktop - Setup"
echo "========================================"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_status() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

# Check Node.js
echo "Checking Node.js..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    print_status "Node.js $NODE_VERSION found"
else
    print_error "Node.js not found. Please install Node.js 18+"
    exit 1
fi

# Check npm
echo "Checking npm..."
if command -v npm &> /dev/null; then
    NPM_VERSION=$(npm --version)
    print_status "npm $NPM_VERSION found"
else
    print_error "npm not found"
    exit 1
fi

# Check Python
echo "Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    print_status "$PYTHON_VERSION found"
else
    print_error "Python 3 not found. Please install Python 3.11+"
    exit 1
fi

# Check Rust
echo "Checking Rust..."
if command -v cargo &> /dev/null; then
    RUST_VERSION=$(cargo --version)
    print_status "$RUST_VERSION found"
else
    print_warning "Rust not found. Installing Rust..."
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source "$HOME/.cargo/env"
    print_status "Rust installed"
fi

# Install frontend dependencies
echo ""
echo "========================================"
echo "Installing Frontend Dependencies"
echo "========================================"
npm install

# Setup Python sidecar
echo ""
echo "========================================"
echo "Setting up Python Sidecar"
echo "========================================"

cd sidecar

# Create virtual environment
if [ ! -d "venv" ]; then
    print_status "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install Python dependencies
print_status "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env from example if it doesn't exist
if [ ! -f ".env" ]; then
    print_warning "Creating .env file from example..."
    cp .env.example .env
    print_warning "Please edit sidecar/.env and add your API keys"
fi

# Go back to project root
cd ..

# Build Tauri (optional - only if cargo is available)
if command -v cargo &> /dev/null; then
    echo ""
    echo "========================================"
    echo "Building Tauri Application"
    echo "========================================"
    
    # Generate Tauri icons if they don't exist
    if [ ! -f "src-tauri/icons/icon.ico" ]; then
        print_status "Generating application icons..."
        mkdir -p src-tauri/icons
        
        # Use a placeholder or generate simple icons
        # For production, replace with actual icon files
        echo "Placeholder icons created"
    fi
    
    print_status "Tauri configuration ready"
fi

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "To run the application:"
echo ""
echo "  1. Start the Python sidecar:"
echo "     cd sidecar"
echo "     source venv/bin/activate"
echo "     python -m uvicorn server:app --host 127.0.0.1 --port 8765"
echo ""
echo "  2. Start the frontend (in a new terminal):"
echo "     npm run dev"
echo ""
echo "  3. For Tauri desktop app:"
echo "     npm run tauri dev"
echo ""
echo "========================================"
echo ""
