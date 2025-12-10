"""
Quick test script to verify the ML service is working
Run this after starting ml_api.py to test predictions
"""

import requests
import json

ML_SERVICE_URL = "http://localhost:5000"

def test_health():
    """Test the health endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{ML_SERVICE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Service is healthy!")
            print(f"   Model loaded: {data.get('model_loaded', False)}")
            print(f"   Device: {data.get('device', 'unknown')}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to ML service at {ML_SERVICE_URL}")
        print("   Make sure the service is running: python ml_api.py")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_prediction(text, expected_toxic=True):
    """Test a single prediction"""
    print(f"\nTesting prediction for: '{text}'")
    try:
        response = requests.post(
            f"{ML_SERVICE_URL}/predict",
            json={"text": text},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            is_toxic = data.get('is_toxic', False)
            toxic_prob = data.get('toxic_probability', 0)
            label = data.get('label', 'Unknown')
            sentiment = data.get('sentiment_label', 'Unknown')
            
            print(f"   Result: {label} ({sentiment})")
            print(f"   Toxic probability: {toxic_prob:.4f}")
            print(f"   Is toxic: {is_toxic}")
            
            if expected_toxic and is_toxic:
                print(f"   ✅ Correctly identified as toxic")
            elif not expected_toxic and not is_toxic:
                print(f"   ✅ Correctly identified as normal")
            else:
                print(f"   ⚠️  Unexpected result (expected {'toxic' if expected_toxic else 'normal'})")
            
            return True
        else:
            print(f"   ❌ Prediction failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("ML Service Test Script")
    print("=" * 60)
    
    # Test health
    if not test_health():
        print("\n❌ Service is not available. Please start it first:")
        print("   python ml_api.py")
        exit(1)
    
    # Test toxic messages
    print("\n" + "=" * 60)
    print("Testing TOXIC messages (should be classified as toxic)")
    print("=" * 60)
    
    toxic_tests = [
        "i want to kill myself",
        "You are a stupid idiot.",
        "I will kill you.",
        "Go fuck yourself.",
    ]
    
    for text in toxic_tests:
        test_prediction(text, expected_toxic=True)
    
    # Test normal messages
    print("\n" + "=" * 60)
    print("Testing NORMAL messages (should be classified as normal)")
    print("=" * 60)
    
    normal_tests = [
        "This movie is great!",
        "What the hell is going on?",
        "Damn, I lost my keys.",
        "This weather is awesome!",
    ]
    
    for text in normal_tests:
        test_prediction(text, expected_toxic=False)
    
    print("\n" + "=" * 60)
    print("✅ Testing complete!")
    print("=" * 60)

