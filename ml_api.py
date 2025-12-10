"""
Flask API service for RoBERTa-based toxic comment classification
This service loads the trained model and provides a REST API endpoint for predictions
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for .NET API calls

# Global variables for model and tokenizer
model = None
tokenizer = None
device = "cuda" if torch.cuda.is_available() else "cpu"
best_threshold = 0.5  # Default threshold, can be updated after model training

def load_model(model_path="roberta_smart_moderator", threshold=0.5):
    """Load the trained RoBERTa model and tokenizer"""
    global model, tokenizer, best_threshold
    
    try:
        logger.info(f"Loading model from {model_path}...")
        model_ckpt = "roberta-base"
        
        # Load tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_ckpt)
        
        # Load model
        if os.path.exists(model_path):
            logger.info(f"Loading trained model from {model_path}")
            model = AutoModelForSequenceClassification.from_pretrained(model_path)
        else:
            logger.warning(f"Model path {model_path} not found, using base model")
            model = AutoModelForSequenceClassification.from_pretrained(model_ckpt, num_labels=2)
        
        model.to(device)
        model.eval()
        best_threshold = threshold
        
        if device == "cuda":
            logger.info(f"Model loaded successfully on {device}")
            logger.info(f"GPU: {torch.cuda.get_device_name(0)}")
            logger.info(f"CUDA Version: {torch.version.cuda}")
        else:
            logger.info(f"Model loaded successfully on {device}")
            logger.info("⚠️  For faster inference, install PyTorch with CUDA support")
        logger.info(f"Using threshold: {best_threshold}")
        return True
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        return False

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    health_info = {
        "status": "healthy",
        "model_loaded": model is not None,
        "device": device
    }
    if device == "cuda" and torch.cuda.is_available():
        health_info["gpu_name"] = torch.cuda.get_device_name(0)
        health_info["cuda_version"] = torch.version.cuda
    return jsonify(health_info), 200

@app.route('/predict', methods=['POST'])
def predict():
    """Predict if a text is toxic or not"""
    if model is None or tokenizer is None:
        return jsonify({
            "error": "Model not loaded. Please train and save the model first."
        }), 503
    
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({"error": "Missing 'text' field in request body"}), 400
        
        text = data['text']
        
        if not isinstance(text, str) or len(text.strip()) == 0:
            return jsonify({"error": "Text must be a non-empty string"}), 400
        
        # Tokenize and predict
        inputs = tokenizer(
            text,
            padding=True,
            truncation=True,
            max_length=128,
            return_tensors="pt"
        ).to(device)
        
        with torch.no_grad():
            outputs = model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
            toxic_prob = probs[0][1].item()
            normal_prob = probs[0][0].item()
        
        # Determine verdict based on threshold
        is_toxic = toxic_prob > best_threshold
        label = "Toxic" if is_toxic else "Normal"
        
        # Map to sentiment labels (Toxic -> Negative, Normal -> Neutral/Positive)
        sentiment_label = "Negative" if is_toxic else "Neutral"
        
        return jsonify({
            "text": text,
            "toxic_probability": round(toxic_prob, 4),
            "normal_probability": round(normal_prob, 4),
            "is_toxic": is_toxic,
            "label": label,
            "sentiment_label": sentiment_label,
            "score": round(toxic_prob, 4),  # Score for .NET compatibility
            "threshold": best_threshold
        }), 200
        
    except Exception as e:
        logger.error(f"Error during prediction: {str(e)}")
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

@app.route('/predict/batch', methods=['POST'])
def predict_batch():
    """Predict multiple texts at once"""
    if model is None or tokenizer is None:
        return jsonify({
            "error": "Model not loaded. Please train and save the model first."
        }), 503
    
    try:
        data = request.get_json()
        
        if not data or 'texts' not in data:
            return jsonify({"error": "Missing 'texts' field in request body (should be an array)"}), 400
        
        texts = data['texts']
        
        if not isinstance(texts, list):
            return jsonify({"error": "'texts' must be an array"}), 400
        
        if len(texts) == 0:
            return jsonify({"error": "Texts array cannot be empty"}), 400
        
        # Tokenize all texts
        inputs = tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=128,
            return_tensors="pt"
        ).to(device)
        
        with torch.no_grad():
            outputs = model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
        
        results = []
        for text, prob in zip(texts, probs):
            toxic_prob = prob[1].item()
            normal_prob = prob[0].item()
            is_toxic = toxic_prob > best_threshold
            label = "Toxic" if is_toxic else "Normal"
            sentiment_label = "Negative" if is_toxic else "Neutral"
            
            results.append({
                "text": text,
                "toxic_probability": round(toxic_prob, 4),
                "normal_probability": round(normal_prob, 4),
                "is_toxic": is_toxic,
                "label": label,
                "sentiment_label": sentiment_label,
                "score": round(toxic_prob, 4)
            })
        
        return jsonify({
            "results": results,
            "count": len(results),
            "threshold": best_threshold
        }), 200
        
    except Exception as e:
        logger.error(f"Error during batch prediction: {str(e)}")
        return jsonify({"error": f"Batch prediction failed: {str(e)}"}), 500

if __name__ == '__main__':
    # Load model on startup
    model_path = os.getenv('MODEL_PATH', 'roberta_smart_moderator')
    
    # Try to read threshold from file, otherwise use environment variable or default
    threshold = 0.5
    threshold_file = os.path.join(model_path, 'threshold.txt')
    if os.path.exists(threshold_file):
        try:
            with open(threshold_file, 'r') as f:
                threshold = float(f.read().strip())
            logger.info(f"Loaded threshold from file: {threshold}")
        except Exception as e:
            logger.warning(f"Could not read threshold from file: {e}, using default 0.5")
            threshold = float(os.getenv('THRESHOLD', '0.5'))
    else:
        threshold = float(os.getenv('THRESHOLD', '0.5'))
    
    if load_model(model_path, threshold):
        port = int(os.getenv('PORT', 5000))
        host = os.getenv('HOST', '0.0.0.0')
        logger.info(f"Starting ML API server on {host}:{port}")
        app.run(host=host, port=port, debug=False)
    else:
        logger.error("Failed to load model. Exiting.")
        exit(1)

