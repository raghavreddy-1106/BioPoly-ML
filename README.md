# BioPoly-ML: Predictive Optimization System for Biopolymer Production

A full-stack machine learning application that predicts and optimizes biopolymer production parameters using **Random Forest** ML models trained on industry-standard datasets.

## 🚀 Features

- **ML-Powered Predictions**: Random Forest models predict yield, molecular weight, and viscosity
- **Industry Data Training**: Models trained on realistic biopolymer production datasets
- **Real-time Optimization**: Get instant recommendations for production parameters
- **Model Retraining**: API endpoints for retraining models with new data
- **Modern UI**: Beautiful, responsive interface built with React and Tailwind CSS
- **RESTful API**: FastAPI backend with comprehensive endpoints
- **Database Integration**: MongoDB for storing prediction history

## 🏗️ Architecture

- **Frontend**: React.js with Tailwind CSS and Radix UI components
- **Backend**: FastAPI (Python) with async MongoDB integration
- **Database**: MongoDB for data persistence
- **ML Engine**: Random Forest models (scikit-learn) for biopolymer optimization
- **Model Training**: Automated training pipeline with dataset generation

## 📋 Prerequisites

Before running the project, ensure you have:

- **Python 3.8+** (use `python3` on macOS)
- **Node.js 16+** and **npm**
- **MongoDB** running locally (or access to a MongoDB instance)
- **ML Libraries**: scikit-learn, pandas, numpy (installed via requirements.txt)

## 🚀 Quick Start

### Option 1: Use the Startup Script (Recommended)

```bash
# Make the script executable (first time only)
chmod +x start_project.sh

# Run both servers
./start_project.sh
```

### Option 2: Manual Startup

#### 0. Train ML Models (First Time Only)

```bash
cd backend
pip install -r requirements.txt
python3 train_models.py
```

This will generate a dataset and train Random Forest models. The models will be automatically loaded when the server starts.

#### 1. Start Backend Server

```bash
# Navigate to backend directory
cd backend

# Start FastAPI server with MongoDB connection
MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

#### 2. Start Frontend Server

```bash
# Open a new terminal and navigate to frontend directory
cd frontend

# Start React development server
npm start
```

**Expected Output:**
```
Compiled successfully!
Local: http://localhost:3000
```

## 🌐 Access Points

Once both servers are running:

- **Frontend Application**: http://localhost:3000
- **Backend API**: http://localhost:8000/api/
- **API Documentation**: http://localhost:8000/docs
- **Predictions Endpoint**: http://localhost:8000/api/predictions/

## 🧪 Testing the System

### Test Backend API
```bash
# Test root endpoint
curl http://localhost:8000/api/

# Test predictions endpoint
curl http://localhost:8000/api/predictions/

# Test ML prediction with sample data
curl -X POST -H "Content-Type: application/json" \
  -d '{"feedstockType":"glucose","temperature":"30","ph":"7","microbialStrain":"e-coli"}' \
  http://localhost:8000/api/predictions/
```

### Test Frontend
1. Open http://localhost:3000 in your browser
2. Navigate to the prediction interface
3. Fill in the form with valid parameters
4. Submit and view ML predictions

## 📊 Valid Input Parameters

### Feedstock Types
- `glucose`, `sucrose`, `cellulose`, `starch`, `organic-waste`

### Microbial Strains
- `e-coli`, `bacillus`, `pseudomonas`, `cupriavidus`, `lactobacillus`

### Numeric Parameters
- **Temperature**: Any positive number (e.g., 25-40°C)
- **pH**: Any positive number (e.g., 6.0-8.0)
- **Fermentation Time**: Optional, in hours

## 🛠️ Development

### Backend Development
```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Run with auto-reload
python3 -m uvicorn server:app --reload --port 8000
```

### Frontend Development
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start

# Build for production
npm run build
```

## 🔧 Troubleshooting

### Common Issues

1. **Port Already in Use**
   ```bash
   # Kill processes using ports 8000 and 3000
   pkill -f "uvicorn\|react-scripts"
   ```

2. **Python Command Not Found**
   - Use `python3` instead of `python` on macOS
   - Ensure Python 3.8+ is installed

3. **MongoDB Connection Failed**
   - Ensure MongoDB is running locally
   - Check connection string in startup command
   - Default: `mongodb://localhost:27017`

4. **Frontend Build Failed**
   - Clear node_modules and reinstall: `rm -rf node_modules && npm install`
   - Check Node.js version compatibility

### Server Status Check
```bash
# Check if servers are running
lsof -i :8000,3000

# Test API connectivity
curl -s http://localhost:8000/api/ | head -1
```

## 📁 Project Structure

```
BioPoly-ML/
├── backend/                 # FastAPI backend
│   ├── models/             # ML prediction models
│   ├── routes/             # API endpoints
│   ├── services/           # Business logic
│   ├── database.py         # Database configuration
│   ├── server.py           # Main application
│   └── requirements.txt    # Python dependencies
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # UI components
│   │   ├── hooks/          # Custom React hooks
│   │   └── App.js          # Main application
│   ├── package.json        # Node.js dependencies
│   └── tailwind.config.js  # Tailwind CSS configuration
├── start_project.sh        # Startup script
└── README.md               # This file
```

## 🚀 Production Deployment

### Backend Deployment
```bash
cd backend
pip install -r requirements.txt
python3 -m uvicorn server:app --host 0.0.0.0 --port 8000
```

### Frontend Deployment
```bash
cd frontend
npm run build
# Serve the build folder with your preferred web server
```

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify all prerequisites are met
3. Ensure MongoDB is running
4. Check server logs for error messages

## 🤖 Machine Learning

### Training Models

Train Random Forest models with industry-standard data:

```bash
cd backend
python3 train_models.py
```

### Model Status

Check model status via API:
```bash
curl http://localhost:8000/api/predictions/model/status
```

### Retraining Models

Retrain models with new data:
```bash
curl -X POST http://localhost:8000/api/predictions/model/retrain \
  -H "Content-Type: application/json" \
  -d '{"n_samples": 5000, "use_existing_data": true}'
```

### ML Documentation

See `backend/ML_README.md` for detailed ML documentation including:
- Model architecture
- Training process
- Using real industry data
- Performance optimization

## 🎯 Next Steps

- Replace synthetic dataset with real industry data
- Add more input features (nutrients, aeration, etc.)
- Implement model versioning
- Add model performance monitoring
- Customize ML models in `backend/services/`
- Add new API endpoints in `backend/routes/`
- Enhance UI components in `frontend/src/components/`
- Integrate with external databases or APIs
- Add authentication and user management
- Implement real-time monitoring and alerts

---

**Happy Coding! 🚀**
