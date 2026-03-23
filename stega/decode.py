"""
LSB Steganography Decoder

This module provides functionality to extract hidden messages from PNG images
using Least Significant Bit (LSB) steganography decoding.
"""

import os
import struct
from typing import Optional
from PIL import Image
import numpy as np


def decode_message_from_image(image_path: str) -> str:
    """
    Decode a hidden message from a PNG image using LSB steganography.
    
    Reads the least significant bit of each RGB channel to reconstruct
    the original message. First reads 4 bytes for message length, then
    reads the specified number of message bytes.
    
    Args:
        image_path (str): Path to the PNG image containing hidden message
        
    Returns:
        str: The decoded message
        
    Raises:
        FileNotFoundError: If the image file doesn't exist
        Exception: If there's an error during decoding
    """
    
    # Check if image exists
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image file not found: {image_path}")
    
    try:
        # Load the image
        image = Image.open(image_path)
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Convert image to numpy array
        img_array = np.array(image)
        
        # Flatten the image array for easier bit extraction
        flat_img = img_array.flatten()
        
        # Extract bits from LSB of image pixels
        extracted_bits = []
        for pixel_value in flat_img:
            # Extract the least significant bit
            extracted_bits.append(pixel_value & 1)
        
        # First, try to read the message length (first 32 bits = 4 bytes)
        if len(extracted_bits) < 32:
            return ""  # Not enough data for even the length header
        
        # Convert first 32 bits to bytes to get message length
        length_bits = extracted_bits[:32]
        length_bytes = []
        
        for i in range(0, 32, 8):  # Process 8 bits at a time
            byte_value = 0
            for j in range(8):
                if i + j < len(length_bits):
                    byte_value = (byte_value << 1) | length_bits[i + j]
            length_bytes.append(byte_value)
        
        # Convert length bytes to integer (big-endian, matching encode)
        try:
            message_length = struct.unpack('>I', bytes(length_bytes))[0]
        except struct.error:
            return ""  # Invalid length data
        
        # Check if we have enough bits for the message
        total_required_bits = 32 + (message_length * 8)  # 32 bits for length + message bits
        if len(extracted_bits) < total_required_bits:
            return ""  # Not enough data for the complete message
        
        # Check for reasonable message length (prevent memory issues)
        if message_length <= 0 or message_length > 1000000:  # 1MB max
            return ""  # Invalid or suspicious message length
        
        # Extract message bits (skip the first 32 bits used for length)
        message_bits = extracted_bits[32:total_required_bits]
        
        # Convert message bits back to bytes
        message_bytes = []
        for i in range(0, len(message_bits), 8):
            if i + 7 < len(message_bits):  # Ensure we have 8 bits
                byte_value = 0
                for j in range(8):
                    byte_value = (byte_value << 1) | message_bits[i + j]
                message_bytes.append(byte_value)
        
        # Convert bytes to string
        try:
            decoded_message = bytes(message_bytes).decode('utf-8')
            return decoded_message
        except UnicodeDecodeError:
            return ""  # Invalid UTF-8 data
        
    except Exception as e:
        if isinstance(e, FileNotFoundError):
            raise
        else:
            raise Exception(f"Error during decoding: {str(e)}")


def check_for_hidden_message(image_path: str) -> bool:
    """
    Check if an image likely contains a hidden message.
    
    This is a simple heuristic that checks if the first 32 bits
    form a reasonable message length.
    
    Args:
        image_path (str): Path to the image file
        
    Returns:
        bool: True if image likely contains a hidden message
    """
    try:
        # Load and process image
        image = Image.open(image_path)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        img_array = np.array(image)
        flat_img = img_array.flatten()
        
        # Need at least 32 bits for length header
        if len(flat_img) < 32:
            return False
        
        # Extract first 32 bits
        length_bits = []
        for i in range(32):
            length_bits.append(flat_img[i] & 1)
        
        # Convert to bytes
        length_bytes = []
        for i in range(0, 32, 8):
            byte_value = 0
            for j in range(8):
                byte_value = (byte_value << 1) | length_bits[i + j]
            length_bytes.append(byte_value)
        
        # Try to decode length
        try:
            message_length = struct.unpack('>I', bytes(length_bytes))[0]
            # Check if length is reasonable
            return 0 < message_length <= 1000000
        except struct.error:
            return False
            
    except Exception:
        return False


def get_message_info(image_path: str) -> dict:
    """
    Get information about a potentially hidden message in an image.
    
    Args:
        image_path (str): Path to the image file
        
    Returns:
        dict: Information about the hidden message
    """
    info = {
        'has_message': False,
        'message_length': 0,
        'total_capacity': 0,
        'utilization': 0.0
    }
    
    try:
        # Check if image exists
        if not os.path.exists(image_path):
            return info
        
        # Load image
        image = Image.open(image_path)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        img_array = np.array(image)
        height, width, channels = img_array.shape
        total_capacity = height * width * 3
        info['total_capacity'] = total_capacity
        
        # Check for hidden message
        if check_for_hidden_message(image_path):
            info['has_message'] = True
            
            # Extract length
            flat_img = img_array.flatten()
            length_bits = []
            for i in range(32):
                length_bits.append(flat_img[i] & 1)
            
            length_bytes = []
            for i in range(0, 32, 8):
                byte_value = 0
                for j in range(8):
                    byte_value = (byte_value << 1) | length_bits[i + j]
                length_bytes.append(byte_value)
            
            try:
                message_length = struct.unpack('>I', bytes(length_bytes))[0]
                info['message_length'] = message_length
                total_used_bits = 32 + (message_length * 8)
                info['utilization'] = (total_used_bits / total_capacity) * 100
            except struct.error:
                pass
        
        return info
        
    except Exception:
        return info


# Example usage
if __name__ == "__main__":
    # Test the decoder
    encoded_image = "encoded_image.png"  # Replace with actual image path
    
    try:
        # Check if image has hidden message
        info = get_message_info(encoded_image)
        print(f"Image info: {info}")
        
        if info['has_message']:
            # Decode the message
            message = decode_message_from_image(encoded_image)
            print(f"Decoded message: {message}")
        else:
            print("No hidden message found in the image.")
            
    except FileNotFoundError:
        print("Encoded image not found. Please provide a valid image path.")
    except Exception as e:
        print(f"Error: {e}")
