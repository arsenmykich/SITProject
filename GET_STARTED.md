# 🚀 Get Started: ML Model Integration

## The Problem
Your chat app is showing "NEUTRAL" for messages like "i want to kill myself" because the ML service isn't running yet.

## Quick Fix (3 Steps)

### Step 1: Train the Model ⏱️ (15-20 minutes, one-time setup)

Open a terminal and run:
```bash
python clasification.py
```

This will:
- Download training data
- Train the RoBERTa model
- Save it to `roberta_smart_moderator/` folder
- Save the optimal threshold

**⚠️ Important:** This takes 15-20 minutes. Let it complete!

### Step 2: Start the ML Service

After training completes, start the API service:

**Windows:**
```bash
start_ml_service.bat
```

**Or manually:**
```bash
python ml_api.py
```

You should see:
```
Loading model from roberta_smart_moderator...
Model loaded successfully on cpu
Starting ML API server on 0.0.0.0:5000
 * Running on http://0.0.0.0:5000
```

**Keep this terminal open!** The service needs to keep running.

### Step 3: Restart Your .NET App

In a **new terminal**, restart your .NET API:
```bash
dotnet run --project ChatApp.API/ChatApp.API.csproj
```

Now test your chat app - messages should be classified correctly!

## Verify It's Working

### Test 1: Check ML Service Health
```bash
curl http://localhost:5000/health
```

Should return:
```json
{"status":"healthy","model_loaded":true,"device":"cpu"}
```

### Test 2: Test a Toxic Message
```bash
curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d "{\"text\": \"i want to kill myself\"}"
```

Should return:
```json
{
  "is_toxic": true,
  "label": "Toxic",
  "sentiment_label": "Negative",
  "toxic_probability": 0.9876
}
```

### Test 3: Use the Test Script
```bash
python test_ml_service.py
```

This will run multiple test cases.

## What's Happening?

1. **Python ML Service** (`ml_api.py`) - Runs your trained RoBERTa model
2. **.NET App** - Calls the Python service for sentiment analysis
3. **Chat App** - Shows the sentiment label on messages

## Current Status

- ✅ Code integration is complete
- ✅ Configuration is set up
- ⏳ **You need to:** Train the model and start the service

## Troubleshooting

### "Model not found" error
- You need to train the model first: `python clasification.py`

### "Connection refused" error
- Make sure `ml_api.py` is running
- Check it's on port 5000: `http://localhost:5000/health`

### Still seeing "NEUTRAL"?
- Check .NET logs - should say "Analyzing sentiment with ML Service"
- If it says "Using mock sentiment analysis", the ML service isn't connected
- Verify the service is running: `curl http://localhost:5000/health`

### Port already in use?
Change the port:
1. Set environment variable: `set PORT=5001` (Windows) or `export PORT=5001` (Linux/Mac)
2. Update `appsettings.json`: `"Url": "http://localhost:5001"`

## Next Steps After Setup

Once everything is working:
1. The ML service should start automatically with your system (see `ML_SERVICE_SETUP.md` for production setup)
2. Monitor the .NET logs to ensure it's using the ML service
3. Test with various messages to verify accuracy

## Need Help?

See `TROUBLESHOOTING.md` for detailed troubleshooting steps.

