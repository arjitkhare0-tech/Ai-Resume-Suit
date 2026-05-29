#!/bin/bash
# Start full stack (requires venv activated and npm install done)
set -e
cd "$(dirname "$0")"
echo "Starting Resume Intelligence Suite..."
echo "Activate venv first: source venv/bin/activate"
npm run dev
