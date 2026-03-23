# Hybrid Caption Stega - Setup Instructions

## Quick Start

### 1. Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
python app.py
```

### 4. Access the Application
Open your browser and navigate to:
```
http://localhost:5000
```

## Important Notes

### Model Loading
- **First-time setup**: The AI model will download and load on first use (~1-2GB download)
- **Initial load time**: May take 30-60 seconds for the first caption generation
- **Subsequent requests**: Much faster as the model stays loaded in memory

### Performance Considerations
- **CPU-only inference**: Default configuration uses CPU, which is slower but works on any machine
- **GPU acceleration**: For faster inference, ensure you have CUDA-compatible GPU and install PyTorch with CUDA support:
  ```bash
  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
  ```
- **Memory requirements**: At least 4GB RAM recommended for smooth operation

### Production Deployment
For production use with Gunicorn:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## Troubleshooting

### Common Issues
1. **Out of memory**: Reduce image size or use smaller images
2. **Model download fails**: Check internet connection and try again
3. **Slow performance**: Consider using GPU or smaller images
4. **File upload errors**: Ensure images are in supported formats (PNG, JPG, JPEG, GIF, BMP)

### Supported Image Formats
- PNG (recommended for steganography)
- JPG/JPEG
- GIF
- BMP

### File Size Limits
- Maximum file size: 16MB
- Recommended image size: Under 5MB for optimal performance
