# Wound Segmentation

A simplified version of Deepskin focused only on wound segmentation using deep learning.

## Installation

1. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

```python
from wound_segmenter import WoundSegmenter

# Initialize the segmenter
segmenter = WoundSegmenter()

# Segment a wound image
mask = segmenter.segment('path_to_your_image.png')

# The mask will have 3 channels:
# - channel 0: background
# - channel 1: body
# - channel 2: wound
```

## Example

```python
import cv2
import matplotlib.pyplot as plt
from wound_segmenter import WoundSegmenter

# Initialize
segmenter = WoundSegmenter()

# Load and segment image
image_path = 'example.png'
img = cv2.imread(image_path)
img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
mask = segmenter.segment(image_path)

# Display results
plt.figure(figsize=(12, 4))
plt.subplot(131)
plt.imshow(img_rgb)
plt.title('Original Image')
plt.axis('off')

plt.subplot(132)
plt.imshow(mask[..., 2], cmap='gray')  # Show wound mask
plt.title('Wound Mask')
plt.axis('off')

# Overlay mask on image
overlay = img_rgb.copy()
overlay[mask[..., 2] > 0] = [255, 0, 0]  # Red overlay for wound
plt.subplot(133)
plt.imshow(cv2.addWeighted(img_rgb, 0.7, overlay, 0.3, 0))
plt.title('Overlay')
plt.axis('off')

plt.show()
```

## Credits

This is a simplified version of the [Deepskin](https://github.com/UniboDIFABiophysics/Deepskin) project, focused only on wound segmentation functionality. 

## Data and models

Data, models, credentials, and any patient or clinical records are not included in this repository.
