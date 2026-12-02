import os
import cv2
import numpy as np
from .model import deepskin_model
from .checkpoints import download_model_weights
from .constants import IMG_SIZE

class WoundSegmenter:
    def __init__(self):
        """Initialize the wound segmentation model."""
        self.model = deepskin_model()
        self._ensure_weights()
        
    def _ensure_weights(self):
        """Check if model weights exist, download if not."""
        local = os.path.dirname(os.path.abspath(__file__))
        weights_dir = os.path.join(local, '..', 'checkpoints')
        os.makedirs(weights_dir, exist_ok=True)
        weights_path = os.path.join(weights_dir, 'efficientnetb3_deepskin_semantic.h5')
        
        if not os.path.exists(weights_path):
            download_model_weights(
                Id='1it-fXhSTFp49kS6I0_ceykZ8jqtYLPkL',
                model_name='efficientnetb3_deepskin_semantic'
            )
        self.model.load_weights(weights_path)

    def _find_reference_dot(self, img):
        """Find the reference dot in the image and return its mask."""
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        
        # Threshold to find dark regions
        _, binary = cv2.threshold(gray, 30, 255, cv2.THRESH_BINARY_INV)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Find the most circular contour
        best_circularity = 0
        reference_mask = np.zeros_like(gray)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            perimeter = cv2.arcLength(contour, True)
            if perimeter > 0:
                circularity = 4 * np.pi * area / (perimeter * perimeter)
                if circularity > best_circularity:
                    best_circularity = circularity
                    # Create mask for this contour
                    reference_mask = np.zeros_like(gray)
                    cv2.drawContours(reference_mask, [contour], -1, 255, -1)
        
        return reference_mask
    
    def segment(self, image_path):
        """
        Segment a wound image.
        
        Args:
            image_path (str): Path to the input image.
            
        Returns:
            numpy.ndarray: A 3-channel mask where:
                - channel 0: background
                - channel 1: body
                - channel 2: wound (with reference dot excluded)
        """
        # Load and preprocess image
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not load image from {image_path}")
            
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Find reference dot
        reference_mask = self._find_reference_dot(img_rgb)
        
        # Resize for model
        resized = cv2.resize(img_rgb, (IMG_SIZE, IMG_SIZE))
        resized = resized.astype('float32') / 255.0
        resized = np.expand_dims(resized, 0)  # Add batch dimension
        
        # Get prediction
        pred = self.model.predict(resized, verbose=0)[0]
        
        # Post-process
        mask = cv2.resize(pred, (img.shape[1], img.shape[0]))
        mask = (mask > 0.5).astype('uint8') * 255
        
        # Remove reference dot from wound mask (channel 2)
        mask[..., 2][reference_mask > 0] = 0
        
        return mask

__all__ = ['WoundSegmenter'] 