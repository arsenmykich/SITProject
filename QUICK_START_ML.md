# Quick Start: ML Model Integration

## 🚀 Quick Setup (3 Steps)

### 1. Train the Model (First Time Only)
```bash
python clasification.py
```
⏱️ Takes 15-20 minutes. Model will be saved to `roberta_smart_moderator/`

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Start the ML API Service

**Windows:**
```bash
start_ml_service.bat
```

**Linux/Mac:**
```bash
chmod +x start_ml_service.sh
./start_ml_service.sh
```

**Or manually:**
```bash
python ml_api.py
```

The service will run on `http://localhost:5000`

### 4. Start Your .NET Application

The .NET app is already configured to use the ML service at `http://localhost:5000`.

Just start your API as usual:
```bash
cd ChatApp.API
dotnet run
```

## ✅ Verification

Test the ML service:
```bash
curl http://localhost:5000/health
```

Test a prediction:
```bash
curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d "{\"text\": \"You are a stupid idiot.\"}"
```

## 📝 Configuration

The ML service URL is configured in `ChatApp.API/appsettings.json`:
```json
{
  "MLService": {
    "Url": "http://localhost:5000"
  }
}
```

Change this if your Python service runs on a different port or machine.

## 🔄 How It Works

1. **Python ML Service** (`ml_api.py`) - Runs RoBERTa model, provides REST API
2. **.NET Service** (`SentimentAnalysisService.cs`) - Calls Python API for predictions
3. **Chat Application** - Uses sentiment analysis for all messages

## 🎯 Priority Order

The .NET app tries services in this order:
1. ✅ **ML Service (Python RoBERTa)** - Your trained model
2. ⚠️ Azure Text Analytics - If configured
3. 🔄 Mock Service - Simple keyword-based fallback

## 📚 More Details

See `ML_SERVICE_SETUP.md` for detailed documentation.

