"""
Example usage of the caption_model module
"""

from model.caption_model import generate_caption, reset_model


def main():
    """Example usage of the caption generation function"""
    
    # Example image path - replace with your actual image
    image_path = "sample_image.jpg"
    
    try:
        print(f"Generating caption for: {image_path}")
        caption = generate_caption(image_path)
        print(f"Generated caption: {caption}")
        
    except FileNotFoundError:
        print(f"Error: Image file '{image_path}' not found.")
        print("Please provide a valid image path.")
        
    except Exception as e:
        print(f"Error generating caption: {e}")


if __name__ == "__main__":
    main()
