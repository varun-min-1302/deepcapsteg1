"""
Example usage of the steganography encoder
"""

from stega.encode import encode_message_in_image, calculate_capacity


def main():
    """Example usage of the LSB steganography encoder"""
    
    # Example paths - replace with your actual image
    input_image = "sample_image.png"
    output_image = "encoded_message.png"
    secret_message = "This is a hidden message using LSB steganography!"
    
    try:
        # Check image capacity first
        capacity = calculate_capacity(input_image)
        print(f"Image capacity: {capacity} bits ({capacity // 8} bytes)")
        print(f"Message length: {len(secret_message.encode('utf-8'))} bytes")
        
        # Encode the message
        encode_message_in_image(input_image, output_image, secret_message)
        print(f"Message successfully hidden in: {output_image}")
        
    except FileNotFoundError:
        print(f"Error: Image file '{input_image}' not found.")
        print("Please provide a valid PNG image path.")
        
    except ValueError as e:
        print(f"Error: {e}")
        
    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
