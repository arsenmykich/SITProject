# ML Service Setup Guide

This guide explains how to set up and run the Python ML service for toxic comment classification using RoBERTa.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Trained model (run `clasification.py` first to train and save the model)

## Step 1: Train and Save the Model

First, you need to train the model using the classification script:

```bash
python clasification.py
```

This will:
- Download and train the RoBERTa model
- Save the trained model to `roberta_smart_moderator/` directory
- Save the optimal threshold to `roberta_smart_moderator/threshold.txt`

**Note:** Training takes 15-20 minutes. The model will be saved automatically.

## Step 2: Install Python Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install torch transformers pandas numpy scikit-learn datasets flask flask-cors
```

## Step 3: Start the ML API Service

### Option A: Using Python directly

```bash
python ml_api.py
```

### Option B: Using environment variables

```bash
# Set custom model path (if different from default)
export MODEL_PATH=roberta_smart_moderator

# Set custom threshold (optional, reads from threshold.txt by default)
export THRESHOLD=0.5

# Set custom port (default is 5000)
export PORT=5000

# Set custom host (default is 0.0.0.0)
export HOST=0.0.0.0

python ml_api.py
```

### Option C: Using gunicorn (for production)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 ml_api:app
```

## Step 4: Verify the Service

Test the health endpoint:

```bash
curl http://localhost:5000/health
```

Expected response:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "device": "cpu"
}
```

Test a prediction:

```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "You are a stupid idiot."}'
```

Expected response:
```json
{
  "text": "You are a stupid idiot.",
  "toxic_probability": 0.9876,
  "normal_probability": 0.0124,
  "is_toxic": true,
  "label": "Toxic",
  "sentiment_label": "Negative",
  "score": 0.9876,
  "threshold": 0.5
}
```

## Step 5: Configure .NET Application

Update `ChatApp.API/appsettings.json`:

```json
{
  "MLService": {
    "Url": "http://localhost:5000"
  }
}
```

If running on a different machine or port, update the URL accordingly.

## API Endpoints

### Health Check
- **GET** `/health`
- Returns service status and model information

### Single Prediction
- **POST** `/predict`
- Request body: `{ "text": "Your text here" }`
- Returns prediction with toxic probability, label, and sentiment

### Batch Prediction
- **POST** `/predict/batch`
- Request body: `{ "texts": ["text1", "text2", "text3"] }`
- Returns predictions for multiple texts

## Troubleshooting

### Model not found error
- Make sure you've run `clasification.py` to train and save the model
- Check that `roberta_smart_moderator/` directory exists
- Verify the model path in environment variable `MODEL_PATH`

### Port already in use
- Change the port using `export PORT=5001` or update the .NET configuration
- Or stop the service using that port

### CUDA/GPU issues
- The service will automatically use CPU if CUDA is not available
- For GPU support, ensure PyTorch with CUDA is installed: `pip install torch --index-url https://download.pytorch.org/whl/cu118`

### Connection refused from .NET
- Ensure the Python service is running
- Check firewall settings
- Verify the URL in `appsettings.json` matches the service URL
- For Docker/remote deployment, ensure the service is bound to `0.0.0.0` not `127.0.0.1`

## Service Priority

The .NET application uses the following priority order:

1. **ML Service (Python RoBERTa)** - If `MLService:Url` is configured
2. **Azure Text Analytics** - If Azure credentials are configured
3. **Mock Service** - Fallback keyword-based analysis

## Production Deployment

For production, consider:

1. **Use a process manager** like systemd, PM2, or supervisor
2. **Use gunicorn** with multiple workers for better performance
3. **Add authentication** to the ML API endpoints
4. **Set up monitoring** and logging
5. **Use HTTPS** for secure communication
6. **Containerize** with Docker for easier deployment

Example systemd service file (`/etc/systemd/system/ml-api.service`):

```ini
[Unit]
Description=ML API Service
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/project
Environment="MODEL_PATH=roberta_smart_moderator"
Environment="PORT=5000"
ExecStart=/usr/bin/python3 /path/to/project/ml_api.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Then enable and start:
```bash
sudo systemctl enable ml-api
sudo systemctl start ml-api
```

