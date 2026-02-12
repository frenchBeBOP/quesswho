# Automatic Face-Centered Image Cropper

Automatically crops images to 33x33mm (or any custom size) centered on detected faces.

## Features

- **Face Detection**: Uses OpenCV's Haar Cascade to detect faces
- **Automatic Centering**: Centers the crop on the detected face
- **Fallback**: If no face is detected, centers on the image middle
- **Batch Processing**: Process entire directories of images
- **Customizable**: Adjust size and DPI as needed
- **Edge Handling**: Smart padding when faces are near image edges

## Installation

1. Install Python 3.7 or higher
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Process a Single Image

```bash
python face_crop.py input.jpg output.jpg
```

### Process an Entire Directory

```bash
python face_crop.py input_folder/ output_folder/
```

### Custom Size and DPI

```bash
# 40x40mm at 600 DPI
python face_crop.py input_folder/ output_folder/ --size 40 --dpi 600
```

## Command Line Options

- `input`: Path to input image or directory
- `output`: Path to output image or directory
- `--size`: Size in millimeters (default: 33mm)
- `--dpi`: Resolution in DPI (default: 300)

## Examples

### Passport Photos (33x33mm)
```bash
python face_crop.py photos/ passport_photos/
```

### ID Cards (35x45mm at 600 DPI)
```bash
python face_crop.py photos/ id_cards/ --size 35 --dpi 600
```

### Custom Square Size
```bash
python face_crop.py portrait.jpg cropped.jpg --size 50 --dpi 300
```

## Output

- Default: 33x33mm at 300 DPI = 390x390 pixels
- Images are saved with the prefix `cropped_` when batch processing
- Original images are not modified

## How It Works

1. **Face Detection**: Uses OpenCV's Haar Cascade classifier to detect faces
2. **Face Selection**: If multiple faces are detected, uses the largest one
3. **Center Calculation**: Calculates the center point of the detected face
4. **Cropping**: Creates a square crop centered on that point
5. **Edge Handling**: If the crop would extend beyond image boundaries, it adjusts and adds white padding if necessary

## Troubleshooting

**No face detected?**
- Ensure the face is clearly visible and front-facing
- Try images with better lighting
- The script will still crop using the image center if no face is found

**Wrong face selected?**
- The script selects the largest face in the image
- For best results, use images with a single prominent face

**Image quality issues?**
- Increase the `--dpi` value for higher resolution output
- Ensure input images are high quality

## Creating A4 Print Layouts

After cropping your images, you can arrange them on A4 pages ready for printing:

### Single A4 Page

```bash
python a4_layout.py cropped_photos/ output_a4.jpg
```

### Multiple A4 Pages (if you have many images)

```bash
python a4_layout.py cropped_photos/ output_folder/ --multi-page
```

### Custom Layout Options

```bash
# Adjust margins and spacing
python a4_layout.py cropped_photos/ output.jpg --margin 15 --spacing 3

# Higher resolution for professional printing
python a4_layout.py cropped_photos/ output.jpg --dpi 600
```

### A4 Layout Features

- **Automatic Grid**: Fits maximum number of 33x33mm images on A4 (210x297mm)
- **Standard layout**: ~5 columns × 7 rows = 35 images per page
- **Two versions**: Clean version for printing + version with cut guides
- **Centered**: Grid is automatically centered on the page
- **Multi-page**: Automatically creates multiple pages if needed

## Complete Workflow

1. **Crop images to 33x33mm:**
   ```bash
   python face_crop.py original_photos/ cropped_photos/
   ```

2. **Arrange on A4 pages:**
   ```bash
   python a4_layout.py cropped_photos/ print_layout.jpg
   ```

3. **Print the A4 layout at 300 DPI** and cut along the guides!

## Requirements

- Python 3.7+
- OpenCV (opencv-python)
- NumPy
- Pillow (PIL)

## Notes

- The 33x33mm size at 300 DPI produces 390x390 pixel images
- A4 at 300 DPI is 2480x3508 pixels
- Approximately 35 images fit on one A4 page with standard margins
- For printing, 300 DPI is standard; use 600 DPI for higher quality prints
- Supported formats: JPG, JPEG, PNG, BMP, TIFF
# quesswho
