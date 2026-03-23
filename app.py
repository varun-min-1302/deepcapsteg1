"""
Flask Web Application for DeepCapSteg

This Flask app provides routes for image captioning and steganography functionality.
"""

import os
import time
import logging
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
import tempfile

# Import our custom modules
from model.caption_model import generate_caption
from stega.encode import encode_message_in_image
from stega.decode import decode_message_from_image


# Initialize Flask app
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create necessary directories
UPLOAD_FOLDER = 'temp_uploads'
ENCODED_FOLDER = 'static/encoded'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(ENCODED_FOLDER, exist_ok=True)
os.makedirs('templates', exist_ok=True)
os.makedirs('static', exist_ok=True)


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_secure_filename(original_filename):
    """Generate a secure filename with timestamp"""
    timestamp = int(time.time() * 1000)  # milliseconds
    name, ext = os.path.splitext(secure_filename(original_filename))
    return f"{name}_{timestamp}{ext}"


@app.route('/')
def index():
    """Render the main page"""
    try:
        return render_template('index.html')
    except Exception as e:
        logger.error(f"Error rendering index page: {e}")
        return jsonify({'error': 'Failed to load page'}), 500


@app.route('/generate_caption', methods=['POST'])
def generate_caption_route():
    """Generate caption for uploaded image"""
    try:
        # Check if image file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Check file extension
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed: PNG, JPG, JPEG, GIF, BMP'}), 400
        
        # Generate secure filename
        filename = get_secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        # Save uploaded file
        file.save(filepath)
        logger.info(f"Saved uploaded image: {filename}")
        
        try:
            # Generate caption
            caption = generate_caption(filepath)
            logger.info(f"Generated caption: {caption}")
            
            return jsonify({
                'success': True,
                'caption': caption
            })
            
        finally:
            # Clean up temporary file
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info(f"Cleaned up temporary file: {filename}")
    
    except Exception as e:
        logger.error(f"Error in generate_caption_route: {e}")
        return jsonify({'error': f'Failed to generate caption: {str(e)}'}), 500


@app.route('/encode', methods=['POST'])
def encode_route():
    """Encode secret message into uploaded image"""
    try:
        # Check if image file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Check file extension
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed: PNG, JPG, JPEG, GIF, BMP'}), 400
        
        # Get secret message and caption from form data
        secret_message = request.form.get('secret', '').strip()
        caption = request.form.get('caption', '').strip()
        
        if not secret_message:
            return jsonify({'error': 'No secret message provided'}), 400
        
        if not caption:
            return jsonify({'error': 'No caption provided'}), 400
        
        # Generate secure filenames
        input_filename = get_secure_filename(file.filename)
        input_filepath = os.path.join(UPLOAD_FOLDER, input_filename)
        
        timestamp = int(time.time() * 1000)
        output_filename = f"encoded_{timestamp}.png"
        output_filepath = os.path.join(ENCODED_FOLDER, output_filename)
        
        # Save uploaded file
        file.save(input_filepath)
        logger.info(f"Saved uploaded image: {input_filename}")
        
        try:
            # Encode secret message into image
            encode_message_in_image(input_filepath, output_filepath, secret_message, caption)
            logger.info(f"Encoded message into: {output_filename}")
            
            # Return download URL
            download_url = f"/static/encoded/{output_filename}"
            
            return jsonify({
                'success': True,
                'download_url': download_url,
                'message': 'Message successfully encoded in image'
            })
            
        finally:
            # Clean up temporary input file
            if os.path.exists(input_filepath):
                os.remove(input_filepath)
                logger.info(f"Cleaned up temporary file: {input_filename}")
    
    except Exception as e:
        logger.error(f"Error in encode_route: {e}")
        return jsonify({'error': f'Failed to encode message: {str(e)}'}), 500


@app.route('/decode', methods=['POST'])
def decode_route():
    """Decode secret message from uploaded image"""
    try:
        # Check if image file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Check file extension
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed: PNG, JPG, JPEG, GIF, BMP'}), 400
        
        # Generate secure filename
        filename = get_secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        # Save uploaded file
        file.save(filepath)
        logger.info(f"Saved uploaded image: {filename}")
        
        try:
            # Decode secret message from image
            secret_message = decode_message_from_image(filepath)
            logger.info(f"Decoded message: {secret_message}")
            
            if not secret_message:
                return jsonify({
                    'success': True,
                    'secret': '',
                    'message': 'No hidden message found in image'
                })
            
            return jsonify({
                'success': True,
                'secret': secret_message,
                'message': 'Message successfully decoded'
            })
            
        finally:
            # Clean up temporary file
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info(f"Cleaned up temporary file: {filename}")
    
    except Exception as e:
        logger.error(f"Error in decode_route: {e}")
        return jsonify({'error': f'Failed to decode message: {str(e)}'}), 500


@app.route('/static/encoded/<filename>')
def download_encoded(filename):
    """Serve encoded images for download"""
    try:
        return send_from_directory(ENCODED_FOLDER, filename)
    except Exception as e:
        logger.error(f"Error serving encoded file {filename}: {e}")
        return jsonify({'error': 'File not found'}), 404


@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    return jsonify({'error': 'File too large. Maximum size is 16MB'}), 413


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({'error': 'Page not found'}), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {e}")
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("Starting DeepCapSteg Flask Application...")
    print("Available routes:")
    print("  GET  /                 - Main page")
    print("  POST /generate_caption - Generate image caption")
    print("  POST /encode          - Encode message in image")
    print("  POST /decode          - Decode message from image")
    print("\nStarting server on http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
