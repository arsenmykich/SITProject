# 🔧 Debug Steps - ML Service Not Working

## ✅ What We Know

1. **ML Service is running** - Health check works
2. **ML Service works correctly** - Returns "Negative" for "i want to kill myself"
3. **Configuration is correct** - `appsettings.json` has MLService:Url
4. **Chat app still shows "NEUTRAL"** - Not using ML service

## 🔍 Most Likely Issues

### Issue 1: .NET App Not Restarted
**Solution:** Restart your .NET application after starting the ML service.

### Issue 2: Azure Taking Priority
**Solution:** I've disabled Azure in `appsettings.json`. Restart .NET app.

### Issue 3: Connection Error Being Silently Caught
**Solution:** Enhanced logging added. Check .NET logs for errors.

## 🚀 Steps to Fix

### Step 1: Verify ML Service is Running
```bash
curl http://localhost:5000/health
```

Should return: `{"status":"healthy","model_loaded":true,"device":"cuda"}`

### Step 2: Test ML Service Directly
```powershell
$body = @{text='i want to kill myself'} | ConvertTo-Json
Invoke-RestMethod -Uri 'http://localhost:5000/predict' -Method Post -Body $body -ContentType 'application/json'
```

Should return: `sentiment_label: "Negative"`, `is_toxic: True`

### Step 3: Restart .NET Application

**Stop the current .NET app** (Ctrl+C), then:
```bash
dotnet run --project ChatApp.API/ChatApp.API.csproj
```

### Step 4: Check .NET Logs

Look for these messages in the .NET console:

**✅ Good signs:**
```
ML Service configured: http://localhost:5000
🔍 Attempting to use ML Service at http://localhost:5000
Analyzing sentiment with ML Service (RoBERTa): i want to kill myself
✅ ML Service returned: Negative (score: 0.8601)
```

**❌ Bad signs:**
```
⚠️ ML Service not configured
❌ HTTP error calling ML Service
❌ Timeout calling ML Service
Using mock sentiment analysis
```

### Step 5: Test in Chat App

1. Send message: "i want to kill myself"
2. Should show: **"NEGATIVE"** or **"TOXIC"**
3. NOT: "NEUTRAL"

## 🔧 Enhanced Logging

I've added detailed logging to help debug:
- Shows when ML Service is attempted
- Shows connection errors with details
- Shows timeouts
- Shows when falling back to other services

## 🐛 Common Errors

### "Connection refused"
- ML service not running
- Wrong port (check `appsettings.json`)
- Firewall blocking connection

### "Timeout"
- ML service too slow
- Increase timeout in `SentimentAnalysisService.cs` (currently 30 seconds)

### "ML Service not configured"
- Check `appsettings.json` has `MLService:Url`
- Restart .NET app after changing config

## ✅ Verification Checklist

- [ ] ML service running (`curl http://localhost:5000/health`)
- [ ] ML service returns correct predictions (test with PowerShell)
- [ ] Azure disabled in `appsettings.json` (I did this)
- [ ] .NET app restarted after changes
- [ ] .NET logs show "ML Service configured"
- [ ] .NET logs show "Attempting to use ML Service"
- [ ] Chat app shows "NEGATIVE" for toxic messages

## 🆘 Still Not Working?

1. **Check .NET logs** - Look for error messages
2. **Check ML service logs** - Look for incoming requests
3. **Test ML service directly** - Verify it works
4. **Check network** - Can .NET reach localhost:5000?
5. **Check configuration** - Verify `appsettings.json`

