"""
Complete Steganography Demo

This script demonstrates both encoding and decoding messages using LSB steganography.
"""

from stega.encode import encode_message_in_image, calculate_capacity
from stega.decode import decode_message_from_image, get_message_info


def main():
    """Complete demonstration of steganography encoding and decoding"""
    
    # Configuration
    input_image = "sample_image.png"  # Replace with your actual image
    encoded_image = "hidden_message.png"
    secret_message = "This is a top-secret message hidden using LSB steganography! 🔐"
    
    print("=== LSB Steganography Demo ===\n")
    
    try:
        # Step 1: Check image capacity
        print("1. Checking image capacity...")
        capacity = calculate_capacity(input_image)
        print(f"   Image capacity: {capacity} bits ({capacity // 8} bytes)")
        print(f"   Message length: {len(secret_message.encode('utf-8'))} bytes")
        
        # Step 2: Encode the message
        print("\n2. Encoding message...")
        encode_message_in_image(input_image, encoded_image, secret_message)
        print(f"   ✓ Message encoded in: {encoded_image}")
        
        # Step 3: Check encoded image info
        print("\n3. Analyzing encoded image...")
        info = get_message_info(encoded_image)
        print(f"   Has hidden message: {info['has_message']}")
        print(f"   Message length: {info['message_length']} bytes")
        print(f"   Capacity utilization: {info['utilization']:.2f}%")
        
        # Step 4: Decode the message
        print("\n4. Decoding message...")
        decoded_message = decode_message_from_image(encoded_image)
        print(f"   Decoded message: '{decoded_message}'")
        
        # Step 5: Verify integrity
        print("\n5. Verifying integrity...")
        if decoded_message == secret_message:
            print("   ✓ Message decoded successfully! Integrity verified.")
        else:
            print("   ✗ Message decoding failed or data corrupted.")
        
        print(f"\n=== Demo Complete ===")
        print(f"Original message: '{secret_message}'")
        print(f"Decoded message:  '{decoded_message}'")
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Please provide a valid PNG image file.")
        
    except ValueError as e:
        print(f"Error: {e}")
        
    except Exception as e:
        print(f"Unexpected error: {e}")


def test_edge_cases():
    """Test various edge cases for the steganography system"""
    
    print("\n=== Testing Edge Cases ===\n")
    
    test_cases = [
        ("Empty message", ""),
        ("Single character", "A"),
        ("Unicode characters", "Hello 世界! 🌍"),
        ("Long message", "A" * 1000),
        ("Special characters", "!@#$%^&*()_+-=[]{}|;':\",./<>?"),
    ]
    
    input_image = "sample_image.png"
    
    for test_name, message in test_cases:
        print(f"Testing: {test_name}")
        try:
            # Encode
            encoded_path = f"test_{test_name.replace(' ', '_').lower()}.png"
            encode_message_in_image(input_image, encoded_path, message)
            
            # Decode
            decoded = decode_message_from_image(encoded_path)
            
            # Verify
            if decoded == message:
                print(f"  ✓ {test_name}: PASS")
            else:
                print(f"  ✗ {test_name}: FAIL")
                print(f"    Original: '{message}'")
                print(f"    Decoded:  '{decoded}'")
                
        except Exception as e:
            print(f"  ✗ {test_name}: ERROR - {e}")


if __name__ == "__main__":
    main()
    
    # Uncomment to run edge case tests
    # test_edge_cases()
