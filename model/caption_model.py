"""
Image Captioning Module

This module provides a simple interface for generating captions from images
using pre-trained Hugging Face models.
"""

import os
from typing import Optional
from transformers import pipeline


# Global variable for model caching
_caption_pipeline: Optional[object] = None


def generate_caption(image_path: str) -> str:
    """
    Generate a caption for the given image using a pre-trained model.
    
    Args:
        image_path (str): Path to the local image file
        
    Returns:
        str: Generated caption for the image
        
    Raises:
        FileNotFoundError: If the image file doesn't exist
        Exception: If there's an error during caption generation
    """
    global _caption_pipeline
    
    # Check if image file exists
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image file not found: {image_path}")
    
    # Lazy load the model only once
    if _caption_pipeline is None:
        try:
            # Using BLIP model as it's more recent and generally performs better
            # Alternative: "nlpconnect/vit-gpt2-image-captioning"
            _caption_pipeline = pipeline(
                "image-to-text",
                model="Salesforce/blip-image-captioning-base",
                device=-1  # Use CPU (set to 0 for GPU if available)
            )
        except Exception as e:
            raise Exception(f"Failed to load captioning model: {str(e)}")
    
    try:
        # Generate caption
        result = _caption_pipeline(image_path)
        
        # Extract the top caption
        if isinstance(result, list) and len(result) > 0:
            caption = result[0].get('generated_text', '')
            return caption.strip()
        else:
            return "No caption generated"
            
    except Exception as e:
        raise Exception(f"Failed to generate caption: {str(e)}")


def reset_model():
    """
    Reset the cached model. Useful for testing or switching models.
    """
    global _caption_pipeline
    _caption_pipeline = None


# Example usage
if __name__ == "__main__":
    # Test the module
    test_image = "test_image.jpg"  # Replace with actual image path
    try:
        caption = generate_caption(test_image)
        print(f"Generated caption: {caption}")
    except FileNotFoundError:
        print("Test image not found. Please provide a valid image path.")
    except Exception as e:
        print(f"Error: {e}")
