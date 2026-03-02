# Fixed: "Could not import module 'server'" Error

## Problem
The error occurred because:
1. Missing environment variables (MONGO_URL, DB_NAME)
2. .env file permission issues
3. Running uvicorn from wrong directory

## Solution Applied

### 1. Fixed server.py
- Made .env file loading optional (won't crash if missing)
- Added default values for MONGO_URL and DB_NAME
- Made environment variables optional

### 2. Fixed database.py
- Made MONGO_URL optional with default value

### 3. Created run_server.sh
- Ensures you run from the correct directory
- Sets default environment variables

## How to Run (3 Ways)

### Method 1: Using the run script (Easiest)
```bash
cd backend
./run_server.sh
```

### Method 2: Manual command (from backend directory)
```bash
cd backend
MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

### Method 3: With .env file (optional)
```bash
cd backend
echo "MONGO_URL=mongodb://localhost:27017" > .env
echo "DB_NAME=biopolyml" >> .env
python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

## Important: Run from backend directory!

**Always run uvicorn from the `backend` directory**, not from the project root.

```bash
# ✅ CORRECT
cd backend
python3 -m uvicorn server:app --reload

# ❌ WRONG (from project root)
python3 -m uvicorn backend.server:app --reload
```

## Verification

Test that the server loads correctly:
```bash
cd backend
python3 -c "from server import app; print('✓ Server loads OK')"
```

## If You Still Get Errors

1. **Check you're in the backend directory:**
   ```bash
   pwd  # Should show: .../BioPoly-ML copy/backend
   ```

2. **Check server.py exists:**
   ```bash
   ls server.py
   ```

3. **Check Python path:**
   ```bash
   python3 -c "import sys; print(sys.path)"
   ```

4. **Try the run script:**
   ```bash
   ./run_server.sh
   ```

## Default Values

If environment variables are not set, the server uses:
- `MONGO_URL`: `mongodb://localhost:27017`
- `DB_NAME`: `biopolyml`

These defaults work for local MongoDB installations.

