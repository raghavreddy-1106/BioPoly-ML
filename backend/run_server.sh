#!/bin/bash

# BioPoly-ML Server Startup Script
# This script ensures the server runs from the correct directory

cd "$(dirname "$0")"

# Set default environment variables if not set
export MONGO_URL=${MONGO_URL:-mongodb://localhost:27017}
export DB_NAME=${DB_NAME:-biopolyml}

echo "Starting BioPoly-ML Server..."
echo "MongoDB URL: $MONGO_URL"
echo "Database: $DB_NAME"
echo "Working directory: $(pwd)"
echo ""

# Run uvicorn from the backend directory
python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload

