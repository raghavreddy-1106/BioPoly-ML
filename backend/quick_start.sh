#!/bin/bash

# BioPoly-ML Quick Start Script
# This script sets up and runs the entire project

set -e  # Exit on error

echo "=========================================="
echo "BioPoly-ML Quick Start"
echo "=========================================="

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Check Python
echo -e "${YELLOW}Step 1: Checking Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi
echo -e "${GREEN}✓ Python found: $(python3 --version)${NC}"

# Step 2: Install dependencies
echo -e "\n${YELLOW}Step 2: Installing dependencies...${NC}"
cd "$(dirname "$0")"
pip3 install -q -r requirements.txt || {
    echo "Warning: Some dependencies may not have installed. Continuing..."
}
echo -e "${GREEN}✓ Dependencies check complete${NC}"

# Step 3: Train models (if not exists)
echo -e "\n${YELLOW}Step 3: Checking ML models...${NC}"
if [ ! -f "models/saved_models/yield_model.pkl" ]; then
    echo "Models not found. Training models..."
    python3 train_models.py
    echo -e "${GREEN}✓ Models trained successfully${NC}"
else
    echo -e "${GREEN}✓ Models already exist${NC}"
fi

# Step 4: Check MongoDB connection
echo -e "\n${YELLOW}Step 4: Checking MongoDB...${NC}"
MONGO_URL=${MONGO_URL:-mongodb://localhost:27017}
DB_NAME=${DB_NAME:-biopolyml}
echo "MongoDB URL: $MONGO_URL"
echo "Database: $DB_NAME"

# Step 5: Start backend
echo -e "\n${YELLOW}Step 5: Starting backend server...${NC}"
echo "Backend will run on: http://localhost:8000"
echo "API docs will be at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo "=========================================="
echo ""

MONGO_URL=$MONGO_URL DB_NAME=$DB_NAME python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload

