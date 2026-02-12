#!/usr/bin/env python3
"""
Automatic Face-Centered Image Cropper
Crops images to 33x33mm, centered on detected faces
"""

import cv2
import numpy as np
from pathlib import Path
import argparse


def mm_to_pixels(mm, dpi=300):
    """Convert millimeters to pixels at given DPI"""
    inches = mm / 25.4
    return int(inches * dpi)


def detect_face(image):
    """
    Detect face in image using OpenCV's Haar Cascade
    Returns the center coordinates of the face, or image center if no face found
    """
    # Load the pre-trained face detector
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )
    
    # Convert to grayscale for detection
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Detect faces
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )
    
    if len(faces) > 0:
        # If multiple faces, use the largest one
        largest_face = max(faces, key=lambda f: f[2] * f[3])
        x, y, w, h = largest_face
        
        # Return center of face
        center_x = x + w // 2
        center_y = y + h // 2
        
        return center_x, center_y, True
    else:
        # No face detected, return image center
        height, width = image.shape[:2]
        return width // 2, height // 2, False


def crop_centered(image, center_x, center_y, size_pixels):
    """
    Crop a square region centered on given coordinates
    Handles edge cases where crop would go outside image bounds
    """
    height, width = image.shape[:2]
    half_size = size_pixels // 2
    
    # Calculate crop boundaries
    left = center_x - half_size
    right = center_x + half_size
    top = center_y - half_size
    bottom = center_y + half_size
    
    # Adjust if crop goes outside image bounds
    if left < 0:
        right -= left
        left = 0
    if right > width:
        left -= (right - width)
        right = width
    if top < 0:
        bottom -= top
        top = 0
    if bottom > height:
        top -= (bottom - height)
        bottom = height
    
    # Ensure we don't go negative after adjustments
    left = max(0, left)
    top = max(0, top)
    right = min(width, right)
    bottom = min(height, bottom)
    
    # Crop the image
    cropped = image[top:bottom, left:right]
    
    # If the cropped image is smaller than requested (edge case),
    # pad it with white background
    if cropped.shape[0] < size_pixels or cropped.shape[1] < size_pixels:
        padded = np.ones((size_pixels, size_pixels, 3), dtype=np.uint8) * 255
        y_offset = (size_pixels - cropped.shape[0]) // 2
        x_offset = (size_pixels - cropped.shape[1]) // 2
        padded[y_offset:y_offset+cropped.shape[0], 
               x_offset:x_offset+cropped.shape[1]] = cropped
        return padded
    
    return cropped


def process_image(input_path, output_path, size_mm=33, dpi=300):
    """
    Process a single image: detect face and crop to specified size
    """
    # Read image
    image = cv2.imread(str(input_path))
    if image is None:
        print(f"Error: Could not read {input_path}")
        return False
    
    # Convert mm to pixels
    size_pixels = mm_to_pixels(size_mm, dpi)
    
    # Detect face
    center_x, center_y, face_found = detect_face(image)
    
    if face_found:
        print(f"✓ Face detected in {input_path.name}")
    else:
        print(f"⚠ No face detected in {input_path.name}, using image center")
    
    # Crop centered on face
    cropped = crop_centered(image, center_x, center_y, size_pixels)
    
    # Save the result
    cv2.imwrite(str(output_path), cropped)
    print(f"  Saved to {output_path}")
    
    return True


def process_directory(input_dir, output_dir, size_mm=33, dpi=300):
    """
    Process all images in a directory
    """
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    # Create output directory if it doesn't exist
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Supported image formats
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
    
    # Find all images
    image_files = [
        f for f in input_path.iterdir() 
        if f.is_file() and f.suffix.lower() in image_extensions
    ]
    
    if not image_files:
        print(f"No images found in {input_dir}")
        return
    
    print(f"Processing {len(image_files)} images...")
    print(f"Output size: {size_mm}x{size_mm}mm at {dpi} DPI ({mm_to_pixels(size_mm, dpi)}x{mm_to_pixels(size_mm, dpi)} pixels)")
    print()
    
    successful = 0
    for img_file in image_files:
        output_file = output_path / f"cropped_{img_file.name}"
        if process_image(img_file, output_file, size_mm, dpi):
            successful += 1
    
    print()
    print(f"Completed: {successful}/{len(image_files)} images processed successfully")


def main():
    parser = argparse.ArgumentParser(
        description='Automatically crop images to 33x33mm centered on faces'
    )
    parser.add_argument(
        'input',
        help='Input image file or directory'
    )
    parser.add_argument(
        'output',
        help='Output image file or directory'
    )
    parser.add_argument(
        '--size',
        type=float,
        default=33,
        help='Size in millimeters (default: 33mm)'
    )
    parser.add_argument(
        '--dpi',
        type=int,
        default=300,
        help='DPI resolution (default: 300)'
    )
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    
    if input_path.is_file():
        # Process single file
        process_image(input_path, Path(args.output), args.size, args.dpi)
    elif input_path.is_dir():
        # Process directory
        process_directory(args.input, args.output, args.size, args.dpi)
    else:
        print(f"Error: {args.input} is not a valid file or directory")


if __name__ == '__main__':
    main()
