# DeepCapSteg

A Flask web application that combines AI-powered image captioning with steganography for hiding secret messages in images.

## Features

- **AI Image Captioning**: Generate descriptive captions for images using Hugging Face transformers
- **LSB Steganography**: Hide secret messages in images using least significant bit encoding
- **Web Interface**: User-friendly web interface for all operations
- **Secure File Handling**: Secure filename generation and temporary file cleanup

## Quick Start

### 1. Setup Virtual Environment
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

## API Endpoints

### GET /
- **Description**: Main web interface
- **Response**: HTML page with upload forms

### POST /generate_caption
- **Description**: Generate AI caption for uploaded image
- **Parameters**: 
  - `image` (file): Image file to caption
- **Response**: JSON with generated caption

### POST /encode
- **Description**: Hide secret message in image using steganography
- **Parameters**:
  - `image` (file): Image file to encode
  - `secret` (string): Secret message to hide
- **Response**: JSON with download URL for encoded image

### POST /decode
- **Description**: Extract hidden message from image
- **Parameters**:
  - `image` (file): Image file with hidden message
- **Response**: JSON with extracted secret message

## File Structure

```
deepcapsteg/
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── model/
│   └── caption_model.py  # AI captioning module
├── stega/
│   ├── encode.py         # Steganography encoder
│   └── decode.py         # Steganography decoder
├── templates/
│   └── index.html        # Web interface
├── static/
│   └── encoded/          # Encoded images storage
└── temp_uploads/         # Temporary file storage
```

## Technical Details

### Image Captioning
- Uses Hugging Face transformers with "Salesforce/blip-image-captioning-base" model
- Supports PNG, JPG, JPEG, GIF, BMP formats
- Lazy loading for efficient model usage

### Steganography
- LSB (Least Significant Bit) encoding in RGB channels
- Message length prefix (4 bytes) for proper decoding
- Capacity validation to prevent oversized messages
- Secure filename generation with timestamps

### Security Features
- File type validation
- Maximum file size limits (16MB)
- Temporary file cleanup
- Secure filename generation

## Requirements

- Python 3.7+
- Flask 2.0+
- PyTorch 1.9+
- Transformers 4.21+
- Pillow 8.3+
- NumPy 1.21+

## Notes

- The application creates necessary directories automatically
- Temporary files are cleaned up after processing
- Encoded images are saved in `static/encoded/` with timestamped filenames
- The AI model loads on first use and caches for subsequent requests
