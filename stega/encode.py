"""
LSB Steganography Encoder

This module provides functionality to hide messages in PNG images using
Least Significant Bit (LSB) steganography.
"""

import os
import struct
from typing import Optional
from PIL import Image
import numpy as np


def encode_message_in_image(input_image_path: str, output_image_path: str, message: str, caption: str = "") -> None:
    """
    Encode a message into a PNG image using LSB steganography.
    
    The message is converted to bytes and prefixed with its length (4 bytes).
    The least significant bit of each RGB channel is replaced with message bits.
    
    Args:
        input_image_path (str): Path to the input PNG image
        output_image_path (str): Path where the encoded image will be saved
        message (str): The message to hide in the image
        caption (str): Optional caption for the image (not currently used in encoding)
        
    Raises:
        FileNotFoundError: If the input image doesn't exist
        ValueError: If the message is too large for the image capacity
        Exception: If there's an error during encoding
    """
    
    # Check if input image exists
    if not os.path.exists(input_image_path):
        raise FileNotFoundError(f"Input image not found: {input_image_path}")
    
    try:
        # Load the image
        image = Image.open(input_image_path)
        
        # Convert to RGB if necessary (handles RGBA, L, etc.)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Convert image to numpy array
        img_array = np.array(image)
        
        # Convert message to bytes
        message_bytes = message.encode('utf-8')
        message_length = len(message_bytes)
        
        # Calculate required bits: 4 bytes for length + message bytes
        total_bytes = 4 + message_length
        total_bits = total_bytes * 8
        
        # Calculate image capacity (number of pixels * 3 channels)
        height, width, channels = img_array.shape
        total_pixels = height * width
        image_capacity = total_pixels * 3  # 3 channels (R, G, B)
        
        # Check if message fits in image
        if total_bits > image_capacity:
            raise ValueError(
                f"Message too large for image. "
                f"Required: {total_bits} bits, Available: {image_capacity} bits. "
                f"Maximum message length: {(image_capacity // 8) - 4} bytes"
            )
        
        # Create the data to encode: length (4 bytes) + message
        length_bytes = struct.pack('>I', message_length)  # Big-endian 4-byte integer
        data_to_encode = length_bytes + message_bytes
        
        # Convert data to bits
        data_bits = []
        for byte in data_to_encode:
            # Convert each byte to 8 bits
            for i in range(7, -1, -1):  # Most significant bit first
                data_bits.append((byte >> i) & 1)
        
        # Flatten the image array for easier manipulation
        flat_img = img_array.flatten()
        
        # Encode the message bits into the LSB of image pixels
        for i, bit in enumerate(data_bits):
            if i < len(flat_img):
                # Clear the LSB and set it to our message bit
                flat_img[i] = (flat_img[i] & 0xFE) | bit
        
        # Reshape back to original image dimensions
        encoded_img_array = flat_img.reshape(img_array.shape)
        
        # Convert back to PIL Image and save
        encoded_image = Image.fromarray(encoded_img_array.astype(np.uint8))
        
        # Ensure output directory exists
        output_dir = os.path.dirname(output_image_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Save as PNG to preserve exact pixel values
        encoded_image.save(output_image_path, 'PNG')
        
        print(f"Message successfully encoded in image: {output_image_path}")
        print(f"Encoded {message_length} bytes ({total_bits} bits) in {total_pixels} pixels")
        
    except Exception as e:
        if isinstance(e, (FileNotFoundError, ValueError)):
            raise
        else:
            raise Exception(f"Error during encoding: {str(e)}")


def calculate_capacity(image_path: str) -> int:
    """
    Calculate the maximum number of bits that can be stored in an image.
    
    Args:
        image_path (str): Path to the image file
        
    Returns:
        int: Maximum number of bits that can be stored
    """
    try:
        image = Image.open(image_path)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        img_array = np.array(image)
        height, width, channels = img_array.shape
        return height * width * 3  # 3 channels (R, G, B)
        
    except Exception as e:
        raise Exception(f"Error calculating capacity: {str(e)}")


# Example usage
if __name__ == "__main__":
    # Test the encoder
    input_img = "sample_image.png"  # Replace with actual image path
    output_img = "encoded_image.png"
    test_message = "This is a secret message!"
    
    try:
        # Check capacity first
        capacity = calculate_capacity(input_img)
        print(f"Image capacity: {capacity} bits ({capacity // 8} bytes)")
        
        # Encode message
        encode_message_in_image(input_img, output_img, test_message)
        
    except FileNotFoundError:
        print("Test image not found. Please provide a valid image path.")
    except Exception as e:
        print(f"Error: {e}")
