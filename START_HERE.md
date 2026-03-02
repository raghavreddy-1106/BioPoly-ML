# 🚀 START HERE - BioPoly-ML Project

## Quick Run (Copy & Paste)

```bash
# 1. Install dependencies
cd backend
pip3 install -r requirements.txt

# 2. Train ML models (first time only, takes ~1 minute)
python3 train_models.py

# 3. Start server
MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

**Done!** Server running at http://localhost:8000

---

## ✅ Verification

Before running, check everything is set up:

```bash
cd backend
python3 verify_setup.py
```

This will tell you what's missing.

---

## 📖 Full Documentation

- **Simple Steps:** `SIMPLE_RUN_STEPS.md` - Step-by-step guide
- **Detailed Setup:** `SETUP_AND_RUN.md` - Complete setup guide
- **ML Documentation:** `backend/ML_README.md` - Machine learning details

---

## 🎯 What You Need

1. **Python 3.8+** ✓ (You have Python 3.13.3)
2. **Dependencies** - Run: `pip3 install -r requirements.txt`
3. **MongoDB** - Running locally or connection string
4. **ML Models** - Run: `python3 train_models.py` (first time)

---

## ⚡ Quick Troubleshooting

**Missing dependencies?**
```bash
pip3 install scikit-learn joblib
```

**Models not found?**
```bash
python3 train_models.py
```

**Port in use?**
```bash
lsof -ti:8000 | xargs kill -9
```

---

## 📝 Test It Works

```bash
# Test API
curl http://localhost:8000/api/

# Test prediction
curl -X POST http://localhost:8000/api/predictions/ \
  -H "Content-Type: application/json" \
  -d '{"feedstockType":"glucose","microbialStrain":"e-coli","temperature":37.0,"ph":7.0,"fermentationTime":48.0}'
```

---

**Ready?** Follow the Quick Run steps above! 🎉

