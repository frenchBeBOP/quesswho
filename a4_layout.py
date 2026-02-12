#!/usr/bin/env python3
"""
A4 Photo Layout Generator
Arranges 33x33mm cropped images on an A4 page for printing
"""

import cv2
import numpy as np
from pathlib import Path
import argparse
from PIL import Image, ImageDraw


def mm_to_pixels(mm, dpi=300):
    """Convert millimeters to pixels at given DPI"""
    inches = mm / 25.4
    return int(inches * dpi)


def create_a4_layout(image_paths, output_path, dpi=300, margin_mm=10, spacing_mm=5):
    """
    Create an A4 page with 33x33mm images arranged in a grid
    
    Args:
        image_paths: List of paths to cropped images
        output_path: Where to save the A4 layout
        dpi: Resolution (default 300)
        margin_mm: Margin around the page in mm (default 10)
        spacing_mm: Spacing between images in mm (default 5)
    """
    # A4 dimensions in mm
    a4_width_mm = 210
    a4_height_mm = 297
    
    # Image size
    image_size_mm = 33
    
    # Convert to pixels
    a4_width_px = mm_to_pixels(a4_width_mm, dpi)
    a4_height_px = mm_to_pixels(a4_height_mm, dpi)
    image_size_px = mm_to_pixels(image_size_mm, dpi)
    margin_px = mm_to_pixels(margin_mm, dpi)
    spacing_px = mm_to_pixels(spacing_mm, dpi)
    
    # Calculate how many images fit
    available_width = a4_width_px - (2 * margin_px)
    available_height = a4_height_px - (2 * margin_px)
    
    cols = (available_width + spacing_px) // (image_size_px + spacing_px)
    rows = (available_height + spacing_px) // (image_size_px + spacing_px)
    
    max_images = rows * cols
    
    print(f"A4 Layout Information:")
    print(f"  Page size: {a4_width_mm}x{a4_height_mm}mm ({a4_width_px}x{a4_height_px}px)")
    print(f"  Image size: {image_size_mm}x{image_size_mm}mm ({image_size_px}x{image_size_px}px)")
    print(f"  Grid: {cols} columns × {rows} rows")
    print(f"  Max images per page: {max_images}")
    print(f"  Margin: {margin_mm}mm, Spacing: {spacing_mm}mm")
    print()
    
    # Create white A4 canvas
    canvas = np.ones((a4_height_px, a4_width_px, 3), dtype=np.uint8) * 255
    
    # Calculate actual starting position to center the grid
    total_grid_width = cols * image_size_px + (cols - 1) * spacing_px
    total_grid_height = rows * image_size_px + (rows - 1) * spacing_px
    
    start_x = (a4_width_px - total_grid_width) // 2
    start_y = (a4_height_px - total_grid_height) // 2
    
    # Place images
    images_placed = 0
    for idx, img_path in enumerate(image_paths[:max_images]):
        row = idx // cols
        col = idx % cols
        
        # Calculate position
        x = start_x + col * (image_size_px + spacing_px)
        y = start_y + row * (image_size_px + spacing_px)
        
        # Read and resize image if needed
        img = cv2.imread(str(img_path))
        if img is None:
            print(f"Warning: Could not read {img_path}")
            continue
        
        # Resize to exact size if needed
        if img.shape[0] != image_size_px or img.shape[1] != image_size_px:
            img = cv2.resize(img, (image_size_px, image_size_px))
        
        # Place image on canvas
        canvas[y:y+image_size_px, x:x+image_size_px] = img
        images_placed += 1
    
    # Add cut lines (optional, subtle gray lines)
    canvas_with_guides = canvas.copy()
    line_color = (200, 200, 200)  # Light gray
    
    # Vertical lines
    for col in range(cols + 1):
        x = start_x + col * (image_size_px + spacing_px) - spacing_px // 2
        if col == 0:
            x = start_x
        elif col == cols:
            x = start_x + total_grid_width
        cv2.line(canvas_with_guides, (x, start_y), (x, start_y + total_grid_height), line_color, 1)
    
    # Horizontal lines
    for row in range(rows + 1):
        y = start_y + row * (image_size_px + spacing_px) - spacing_px // 2
        if row == 0:
            y = start_y
        elif row == rows:
            y = start_y + total_grid_height
        cv2.line(canvas_with_guides, (start_x, y), (start_x + total_grid_width, y), line_color, 1)
    
    # Save both versions
    output_path = Path(output_path)
    
    # Version with guide lines
    guides_path = output_path.parent / f"{output_path.stem}_with_guides{output_path.suffix}"
    cv2.imwrite(str(guides_path), canvas_with_guides)
    
    # Clean version without guides
    cv2.imwrite(str(output_path), canvas)
    
    print(f"✓ Placed {images_placed} images on A4 page")
    print(f"✓ Saved clean version: {output_path}")
    print(f"✓ Saved version with cut guides: {guides_path}")
    
    if len(image_paths) > max_images:
        remaining = len(image_paths) - max_images
        print(f"\n⚠ Warning: {remaining} images didn't fit. Create additional pages or adjust spacing.")
    
    return images_placed


def create_multiple_pages(image_paths, output_dir, dpi=300, margin_mm=10, spacing_mm=5):
    """
    Create multiple A4 pages if there are more images than fit on one page
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Calculate images per page
    a4_width_mm = 210
    a4_height_mm = 297
    image_size_mm = 33
    
    a4_width_px = mm_to_pixels(a4_width_mm, dpi)
    a4_height_px = mm_to_pixels(a4_height_mm, dpi)
    image_size_px = mm_to_pixels(image_size_mm, dpi)
    margin_px = mm_to_pixels(margin_mm, dpi)
    spacing_px = mm_to_pixels(spacing_mm, dpi)
    
    available_width = a4_width_px - (2 * margin_px)
    available_height = a4_height_px - (2 * margin_px)
    
    cols = (available_width + spacing_px) // (image_size_px + spacing_px)
    rows = (available_height + spacing_px) // (image_size_px + spacing_px)
    images_per_page = rows * cols
    
    # Calculate number of pages needed
    num_pages = (len(image_paths) + images_per_page - 1) // images_per_page
    
    print(f"Creating {num_pages} page(s) for {len(image_paths)} images...")
    print()
    
    for page_num in range(num_pages):
        start_idx = page_num * images_per_page
        end_idx = min(start_idx + images_per_page, len(image_paths))
        page_images = image_paths[start_idx:end_idx]
        
        output_file = output_path / f"a4_layout_page_{page_num + 1}.jpg"
        
        print(f"--- Page {page_num + 1} ---")
        create_a4_layout(page_images, output_file, dpi, margin_mm, spacing_mm)
        print()


def main():
    parser = argparse.ArgumentParser(
        description='Arrange 33x33mm images on A4 page(s) for printing'
    )
    parser.add_argument(
        'input_dir',
        help='Directory containing cropped images'
    )
    parser.add_argument(
        'output',
        help='Output file path or directory (for multiple pages)'
    )
    parser.add_argument(
        '--dpi',
        type=int,
        default=300,
        help='DPI resolution (default: 300)'
    )
    parser.add_argument(
        '--margin',
        type=float,
        default=10,
        help='Page margin in mm (default: 10mm)'
    )
    parser.add_argument(
        '--spacing',
        type=float,
        default=5,
        help='Spacing between images in mm (default: 5mm)'
    )
    parser.add_argument(
        '--multi-page',
        action='store_true',
        help='Create multiple pages if needed'
    )
    
    args = parser.parse_args()
    
    # Find all images in input directory
    input_path = Path(args.input_dir)
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
    
    image_files = sorted([
        f for f in input_path.iterdir() 
        if f.is_file() and f.suffix.lower() in image_extensions
    ])
    
    if not image_files:
        print(f"Error: No images found in {args.input_dir}")
        return
    
    print(f"Found {len(image_files)} images")
    print()
    
    if args.multi_page:
        create_multiple_pages(image_files, args.output, args.dpi, args.margin, args.spacing)
    else:
        create_a4_layout(image_files, args.output, args.dpi, args.margin, args.spacing)


if __name__ == '__main__':
    main()
