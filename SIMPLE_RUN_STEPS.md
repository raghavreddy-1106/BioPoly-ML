# Simple Steps to Run BioPoly-ML Project

## 🚀 Quick Start (3 Steps)

### Step 1: Install Dependencies
```bash
cd backend
pip3 install -r requirements.txt
```

**If you get permission errors:**
```bash
pip3 install --user -r requirements.txt
```

### Step 2: Train ML Models
```bash
cd backend
python3 train_models.py
```

**Wait for:** "Models saved successfully!" message (takes ~30-60 seconds)

### Step 3: Start the Server
```bash
cd backend
MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

**You should see:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
INFO:     Random Forest models loaded successfully
```

**That's it!** Your backend is running at http://localhost:8000

---

## 📋 Detailed Steps

### Prerequisites
- Python 3.8+ installed
- pip installed
- MongoDB running (or connection string)

### Complete Setup

#### 1. Verify Setup (Optional)
```bash
cd backend
python3 verify_setup.py
```

This checks if everything is installed correctly.

#### 2. Install Dependencies
```bash
cd backend
pip3 install -r requirements.txt
```

**Required packages:**
- fastapi, uvicorn (web server)
- scikit-learn, joblib (ML models)
- pandas, numpy (data processing)
- motor, pymongo (MongoDB)

#### 3. Train ML Models
```bash
cd backend
python3 train_models.py
```

**What this does:**
- Generates dataset (5000 samples) if not exists
- Trains 6 Random Forest models
- Saves models to `backend/models/saved_models/`

**Expected output:**
```
Dataset loaded: 5000 samples
Training yield model...
Training molecularWeight model...
...
Models saved successfully!
```

#### 4. Start Backend Server

**Option A: With environment variables in command**
```bash
cd backend
MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

**Option B: Create .env file**
```bash
cd backend
echo "MONGO_URL=mongodb://localhost:27017" > .env
echo "DB_NAME=biopolyml" >> .env
python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

**Option C: Use quick start script**
```bash
cd backend
./quick_start.sh
```

#### 5. Start Frontend (Optional, in new terminal)
```bash
cd frontend
npm install  # First time only
npm start
```

Frontend will open at http://localhost:3000

---

## ✅ Verify It's Working

### Test Backend API

**1. Test root endpoint:**
```bash
curl http://localhost:8000/api/
```

**Expected:** `{"message": "BioPolyML API - ..."}`

**2. Check model status:**
```bash
curl http://localhost:8000/api/predictions/model/status
```

**Expected:** JSON with `models_loaded: true` and model metrics

**3. Test prediction:**
```bash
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

**Expected:** JSON with prediction results (yield, molecularWeight, viscosity, etc.)

**4. View API documentation:**
Open browser: http://localhost:8000/docs

---

## 🔧 Troubleshooting

### Error: "ModuleNotFoundError: No module named 'sklearn'"
**Fix:**
```bash
pip3 install scikit-learn joblib
```

### Error: "Models not found"
**Fix:**
```bash
cd backend
python3 train_models.py
```

### Error: "MongoDB connection failed"
**Fix:**
1. Make sure MongoDB is running
2. Check connection string: `mongodb://localhost:27017`
3. For cloud MongoDB, update MONGO_URL

### Error: "Port 8000 already in use"
**Fix:**
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or use different port
python3 -m uvicorn server:app --port 8001
```

### Models not loading
**Check:**
```bash
ls backend/models/saved_models/
```

Should see: `yield_model.pkl`, `molecular_weight_model.pkl`, etc.

If missing, run: `python3 train_models.py`

---

## 📝 Quick Reference

### Common Commands

```bash
# Install dependencies
pip3 install -r requirements.txt

# Train models
python3 train_models.py

# Start server
MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --reload

# Check setup
python3 verify_setup.py

# View API docs
open http://localhost:8000/docs
```

### File Locations

- **Models:** `backend/models/saved_models/`
- **Dataset:** `backend/data/biopolymer_dataset.csv`
- **Server:** `backend/server.py`
- **ML Code:** `backend/services/ml_predictor.py`

---

## 🎯 Next Time You Run

**If models are already trained:**
```bash
cd backend
MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --reload
```

**That's it!** The server will automatically load the trained models.

---

## 📚 More Information

- **ML Documentation:** `backend/ML_README.md`
- **Full Setup Guide:** `SETUP_AND_RUN.md`
- **API Documentation:** http://localhost:8000/docs (when server is running)

---

**Need help?** Check the troubleshooting section or run `python3 verify_setup.py` to diagnose issues.

