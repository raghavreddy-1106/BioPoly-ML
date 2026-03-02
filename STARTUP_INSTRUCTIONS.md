# 🚀 Quick Startup Guide - BioPoly-ML

## ⚡ Fast Start (Recommended)

```bash
# Make startup script executable (first time only)
chmod +x start_project.sh

# Start both servers with one command
./start_project.sh
```

## 🔧 Manual Startup

### 1. Start Backend
```bash
cd backend
MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Start Frontend (in new terminal)
```bash
cd frontend
npm start
```

## 🌐 Access URLs

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000/api/
- **API Docs**: http://localhost:8000/docs

## ⚠️ Important Notes

- Use `python3` (not `python`) on macOS
- Use `npm start` (not `yarn start`)
- Ensure MongoDB is running locally
- Backend must start before frontend

## 🛑 Stop Servers

Press `Ctrl+C` in each terminal window, or:
```bash
pkill -f "uvicorn\|react-scripts"
```

## 📚 Full Documentation

See `README.md` for complete project details and troubleshooting.


