# Simple Setup and Run Guide

## Prerequisites Check

Make sure you have:
- Python 3.8+ installed
- pip installed
- MongoDB running (or MongoDB connection string)

## Step-by-Step Setup

### Step 1: Install Python Dependencies

```bash
cd backend
pip3 install -r requirements.txt
```

If you encounter permission errors, use:
```bash
pip3 install --user -r requirements.txt
```

Or create a virtual environment (recommended):
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Train ML Models

This generates the dataset and trains the Random Forest models:

```bash
cd backend
python3 train_models.py
```

**Expected output:**
- Dataset generation/loading message
- Training progress for 6 models
- Model metrics (R² scores, RMSE, etc.)
- "Models saved successfully!" message

**Time:** Takes about 30-60 seconds

### Step 3: Set Environment Variables

Create a `.env` file in the `backend` directory (optional if using command line):

```bash
cd backend
cat > .env << EOF
MONGO_URL=mongodb://localhost:27017
DB_NAME=biopolyml
EOF
```

Or set them in the command line when starting the server.

### Step 4: Start Backend Server

```bash
cd backend
MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

**Expected output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
INFO:     Random Forest models loaded successfully
```

### Step 5: Start Frontend (in a new terminal)

```bash
cd frontend
npm install  # First time only
npm start
```

**Expected output:**
```
Compiled successfully!
Local: http://localhost:3000
```

## Quick Test

### Test Backend API

```bash
# Test root endpoint
curl http://localhost:8000/api/

# Test model status
curl http://localhost:8000/api/predictions/model/status

# Test prediction
curl -X POST http://localhost:8000/api/predictions/ \
  -H "Content-Type: application/json" \
  -d '{
    "feedstockType": "glucose",
    "microbialStrain": "e-coli",
    "temperature": 37.0,
    "ph": 7.0,
    "fermentationTime": 48.0
  }'
```

### Test Frontend

Open browser: http://localhost:3000

## Troubleshooting

### Error: "Models not found"

**Solution:** Run `python3 train_models.py` first

### Error: "MongoDB connection failed"

**Solutions:**
1. Make sure MongoDB is running: `mongod` or check MongoDB service
2. Update MONGO_URL in your command or .env file
3. For cloud MongoDB, use: `MONGO_URL=mongodb+srv://user:pass@cluster.mongodb.net/`

### Error: "Module not found"

**Solution:** Install dependencies:
```bash
cd backend
pip3 install -r requirements.txt
```

### Error: "Port already in use"

**Solution:** Kill the process using the port:
```bash
# For port 8000 (backend)
lsof -ti:8000 | xargs kill -9

# For port 3000 (frontend)
lsof -ti:3000 | xargs kill -9
```

### Models not loading

**Check:**
1. Models exist in `backend/models/saved_models/`
2. Files: `yield_model.pkl`, `molecular_weight_model.pkl`, etc.
3. Run training again: `python3 train_models.py`

## Quick Run Script

Create a file `quick_start.sh`:

```bash
#!/bin/bash

# Step 1: Install dependencies
echo "Installing dependencies..."
cd backend
pip3 install -r requirements.txt

# Step 2: Train models (if not exists)
if [ ! -f "models/saved_models/yield_model.pkl" ]; then
    echo "Training models..."
    python3 train_models.py
fi

# Step 3: Start backend
echo "Starting backend server..."
MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Step 4: Start frontend (in new terminal)
echo "Starting frontend..."
cd ../frontend
npm start &
FRONTEND_PID=$!

echo "Backend running on http://localhost:8000"
echo "Frontend running on http://localhost:3000"
echo "Press Ctrl+C to stop"

# Wait for user interrupt
trap "kill $BACKEND_PID $FRONTEND_PID" EXIT
wait
```

Make it executable:
```bash
chmod +x quick_start.sh
./quick_start.sh
```

## Verification Checklist

After setup, verify:

- [ ] Dependencies installed (`pip3 list | grep scikit-learn`)
- [ ] Models trained (`ls backend/models/saved_models/`)
- [ ] Backend running (`curl http://localhost:8000/api/`)
- [ ] Models loaded (check server logs for "Random Forest models loaded")
- [ ] Frontend accessible (http://localhost:3000)
- [ ] Prediction works (test API endpoint)

## Next Steps

1. **Use Real Data**: Replace `backend/data/biopolymer_dataset.csv` with industry data
2. **Retrain Models**: Use API endpoint or run `python3 train_models.py` again
3. **Monitor Performance**: Check model metrics via `/api/predictions/model/status`

## Support

For detailed ML documentation, see: `backend/ML_README.md`
For API documentation, visit: http://localhost:8000/docs

