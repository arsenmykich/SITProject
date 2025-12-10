# GPU Setup Guide for ML Model Training

## Current Status
Your PyTorch installation is CPU-only. To use GPU acceleration, you need to install PyTorch with CUDA support.

## Prerequisites

1. **NVIDIA GPU** - You need an NVIDIA GPU with CUDA support
2. **CUDA Toolkit** - NVIDIA's CUDA toolkit (usually comes with GPU drivers)
3. **cuDNN** - Deep learning library (optional but recommended)

## Step 1: Check Your GPU

Check if you have an NVIDIA GPU:
```bash
nvidia-smi
```

If this command works, you have an NVIDIA GPU and drivers installed.

## Step 2: Check CUDA Version

Check your CUDA version:
```bash
nvidia-smi
```

Look for "CUDA Version" in the output (e.g., 11.8, 12.1, etc.)

## Step 3: Install PyTorch with CUDA

### Option A: Using PyTorch Website (Recommended)

1. Go to: https://pytorch.org/get-started/locally/
2. Select your configuration:
   - PyTorch Build: Stable
   - Your OS: Windows
   - Package: pip
   - Language: Python
   - Compute Platform: CUDA (select your CUDA version, e.g., 11.8 or 12.1)

3. Copy the install command and run it. For example:
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```
   (Replace `cu118` with your CUDA version)

### Option B: Common CUDA Versions

**For CUDA 11.8:**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**For CUDA 12.1:**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

**For CUDA 12.4:**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124
```

### Option C: CPU Fallback (If No GPU)

If you don't have a GPU or want to use CPU:
```bash
pip install torch torchvision torchaudio
```

## Step 4: Verify GPU Installation

After installing, verify GPU is available:
```bash
python -c "import torch; print('CUDA available:', torch.cuda.is_available()); print('GPU name:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'No GPU')"
```

You should see:
```
CUDA available: True
GPU name: NVIDIA GeForce RTX 3060
```
(or your GPU model)

## Step 5: Update Training Script

The training script (`clasification.py`) already checks for GPU automatically. It will use GPU if available, CPU otherwise.

However, you can force GPU usage or add more GPU-specific settings:

### Current Code (Auto-detects):
```python
device = "cuda" if torch.cuda.is_available() else "cpu"
```

### Force GPU (if you have multiple GPUs):
```python
device = "cuda:0"  # Use first GPU
# or
device = "cuda:1"  # Use second GPU
```

## Step 6: Training with GPU

Once GPU is available, training will be **much faster**:

- **CPU**: ~15-20 minutes per epoch
- **GPU**: ~2-5 minutes per epoch (depending on GPU)

The script will automatically use GPU if available. You'll see:
```
🚀 Upgrade: Використовуємо RoBERTa на cuda
```

Instead of:
```
🚀 Upgrade: Використовуємо RoBERTa на cpu
```

## Troubleshooting

### Issue: "CUDA out of memory"

**Solution:** Reduce batch size in `clasification.py`:
```python
per_device_train_batch_size=8,  # Reduce from 16
per_device_eval_batch_size=16,  # Reduce from 32
```

### Issue: "CUDA not available" after installation

**Check:**
1. GPU drivers installed? Run `nvidia-smi`
2. CUDA version matches PyTorch? Check PyTorch website
3. Restart terminal after installation
4. Try: `python -c "import torch; print(torch.cuda.is_available())"`

### Issue: "No CUDA-capable device is detected"

**Possible causes:**
- No NVIDIA GPU
- GPU drivers not installed
- CUDA toolkit not installed
- Wrong PyTorch version installed

**Solution:**
- Install GPU drivers from NVIDIA website
- Install CUDA toolkit from NVIDIA
- Reinstall PyTorch with correct CUDA version

## Performance Comparison

| Hardware | Training Time (3 epochs) | Inference Speed |
|----------|-------------------------|-----------------|
| CPU (Intel i7) | ~45-60 minutes | ~100 ms/request |
| GPU (RTX 3060) | ~6-10 minutes | ~5-10 ms/request |
| GPU (RTX 4090) | ~3-5 minutes | ~2-5 ms/request |

## ML API Service with GPU

The ML API service (`ml_api.py`) will also automatically use GPU if available. This makes predictions much faster when handling multiple requests.

## Notes

- GPU training requires more VRAM (video RAM). If you get out-of-memory errors, reduce batch size.
- GPU is optional - CPU training works fine, just slower.
- The code automatically falls back to CPU if GPU is not available.

