# Troubleshooting ML Service Integration

## Problem: Messages showing "NEUTRAL" for clearly toxic content

### Root Cause
The ML service (Python API) is not running, so the .NET app is falling back to the mock service which only does simple keyword matching.

### Solution

#### Step 1: Check if ML Service is Running

Test the service:
```bash
curl http://localhost:5000/health
```

If you get a connection error, the service is not running.

#### Step 2: Train the Model (First Time Only)

If you haven't trained the model yet:
```bash
python clasification.py
```

This takes 15-20 minutes. The model will be saved to `roberta_smart_moderator/` directory.

#### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

#### Step 4: Start the ML Service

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
```

#### Step 5: Verify the Service is Working

Test with a toxic message:
```bash
curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d "{\"text\": \"i want to kill myself\"}"
```

Expected response:
```json
{
  "text": "i want to kill myself",
  "toxic_probability": 0.9876,
  "is_toxic": true,
  "label": "Toxic",
  "sentiment_label": "Negative",
  ...
}
```

#### Step 6: Restart Your .NET Application

After starting the ML service, restart your .NET API:
```bash
dotnet run --project ChatApp.API/ChatApp.API.csproj
```

Check the logs - you should see:
```
Analyzing sentiment with ML Service (RoBERTa): i want to kill myself
ML Service sentiment analysis result: Negative (score: 0.9876, toxic_prob: 0.9876)
```

## Common Issues

### Issue 1: "Model not found" error

**Solution:**
- Make sure you've run `python clasification.py` to train and save the model
- Check that `roberta_smart_moderator/` directory exists
- Verify the model path in environment variable or code

### Issue 2: Port 5000 already in use

**Solution:**
- Change the port: `export PORT=5001` (Linux/Mac) or `set PORT=5001` (Windows)
- Update `appsettings.json`: `"Url": "http://localhost:5001"`

### Issue 3: Connection refused from .NET

**Solution:**
- Ensure Python service is running
- Check firewall settings
- Verify URL in `appsettings.json` matches the service URL
- Make sure service is bound to `0.0.0.0` not `127.0.0.1` (for remote access)

### Issue 4: Still getting "NEUTRAL" for toxic messages

**Check:**
1. Is the ML service running? Test with `curl http://localhost:5000/health`
2. Check .NET logs for errors connecting to ML service
3. Verify the model was trained correctly
4. Test the ML service directly with a toxic message

### Issue 5: Python dependencies missing

**Solution:**
```bash
pip install torch transformers pandas numpy scikit-learn datasets flask flask-cors
```

Or:
```bash
pip install -r requirements.txt
```

## Verification Checklist

- [ ] Model is trained (`roberta_smart_moderator/` directory exists)
- [ ] Python dependencies installed (`pip install -r requirements.txt`)
- [ ] ML service is running (`python ml_api.py`)
- [ ] Health check works (`curl http://localhost:5000/health`)
- [ ] Prediction endpoint works (test with curl)
- [ ] .NET app configuration has correct ML service URL
- [ ] .NET app logs show "Analyzing sentiment with ML Service"
- [ ] Messages are classified correctly (not all "NEUTRAL")

## Testing the Integration

1. **Start ML Service:**
   ```bash
   python ml_api.py
   ```

2. **In another terminal, start .NET API:**
   ```bash
   dotnet run --project ChatApp.API/ChatApp.API.csproj
   ```

3. **Send a test message through the chat app:**
   - Message: "i want to kill myself"
   - Expected: Should show "NEGATIVE" or "TOXIC", NOT "NEUTRAL"

4. **Check .NET logs:**
   - Should see: "Analyzing sentiment with ML Service (RoBERTa)"
   - Should NOT see: "Using mock sentiment analysis"

## Still Having Issues?

1. Check the .NET application logs for detailed error messages
2. Check the Python ML service console output for errors
3. Verify both services are running on the expected ports
4. Test the ML service directly with curl to isolate the issue

