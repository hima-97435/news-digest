#!/bin/bash
# ============================================
# Daily News Digest Agent - Setup Script
# ============================================
# This script sets up the news agent on macOS
# Run: chmod +x setup.sh && ./setup.sh
# ============================================

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project directory
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo -e "${BLUE}╔══════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   📰 News Digest Agent - Setup Script    ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════╝${NC}"
echo ""

# Check Python version
echo -e "${YELLOW}→ Checking Python version...${NC}"
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
    MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
    
    if [ "$MAJOR" -ge 3 ] && [ "$MINOR" -ge 11 ]; then
        echo -e "${GREEN}  ✓ Python $PYTHON_VERSION found${NC}"
    else
        echo -e "${RED}  ✗ Python 3.11+ required, found $PYTHON_VERSION${NC}"
        exit 1
    fi
else
    echo -e "${RED}  ✗ Python 3 not found. Please install Python 3.11+${NC}"
    exit 1
fi

# Create virtual environment
echo ""
echo -e "${YELLOW}→ Creating virtual environment...${NC}"
if [ ! -d "$PROJECT_DIR/venv" ]; then
    python3 -m venv "$PROJECT_DIR/venv"
    echo -e "${GREEN}  ✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}  ✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
source "$PROJECT_DIR/venv/bin/activate"

# Upgrade pip
echo ""
echo -e "${YELLOW}→ Upgrading pip...${NC}"
pip install --upgrade pip --quiet
echo -e "${GREEN}  ✓ pip upgraded${NC}"

# Install dependencies
echo ""
echo -e "${YELLOW}→ Installing dependencies...${NC}"
pip install -r "$PROJECT_DIR/requirements.txt" --quiet
echo -e "${GREEN}  ✓ Dependencies installed${NC}"

# Download NLTK data
echo ""
echo -e "${YELLOW}→ Downloading NLTK data...${NC}"
python3 -c "import nltk; nltk.download('punkt', quiet=True); nltk.download('punkt_tab', quiet=True)" 2>/dev/null || true
echo -e "${GREEN}  ✓ NLTK data downloaded${NC}"

# Create .env file if it doesn't exist
echo ""
if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo -e "${YELLOW}→ Creating .env file from template...${NC}"
    cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/.env"
    echo -e "${GREEN}  ✓ .env file created${NC}"
    echo -e "${YELLOW}  ⚠ Please edit .env with your Telegram credentials${NC}"
else
    echo -e "${GREEN}  ✓ .env file already exists${NC}"
fi

# Create directories
echo ""
echo -e "${YELLOW}→ Creating directories...${NC}"
mkdir -p "$PROJECT_DIR/digests"
mkdir -p "$PROJECT_DIR/logs"
echo -e "${GREEN}  ✓ Directories created${NC}"

# Update plist with correct Python path
echo ""
echo -e "${YELLOW}→ Configuring LaunchAgent...${NC}"
PYTHON_PATH="$PROJECT_DIR/venv/bin/python3"
PLIST_FILE="$PROJECT_DIR/launchd/com.user.newsagent.plist"

# Create updated plist with venv Python
sed -i '' "s|/usr/bin/python3|$PYTHON_PATH|g" "$PLIST_FILE" 2>/dev/null || true
echo -e "${GREEN}  ✓ LaunchAgent configured with venv Python${NC}"

# Summary
echo ""
echo -e "${BLUE}╔══════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║           Setup Complete! 🎉             ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}Next steps:${NC}"
echo ""
echo -e "1. ${YELLOW}Configure Telegram:${NC}"
echo "   Edit .env with your BOT_TOKEN and CHAT_ID"
echo ""
echo -e "2. ${YELLOW}Test the agent:${NC}"
echo "   source venv/bin/activate"
echo "   python3 main.py"
echo ""
echo -e "3. ${YELLOW}Enable daily automation:${NC}"
echo "   cp launchd/com.user.newsagent.plist ~/Library/LaunchAgents/"
echo "   launchctl load ~/Library/LaunchAgents/com.user.newsagent.plist"
echo ""
echo -e "4. ${YELLOW}View logs:${NC}"
echo "   tail -f logs/newsagent.log"
echo ""
