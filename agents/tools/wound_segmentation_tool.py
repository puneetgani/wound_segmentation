"""
Tool for wound segmentation using the existing wound segmentation model.
"""

import os
import logging
import tempfile
from typing import Dict, Any, Optional
import cv2
import numpy as np
from google.adk.tools.tool_context import ToolContext
from wound_segmenter import WoundSegmenter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize the wound segmenter
segmenter = WoundSegmenter()


def segment_wound(image_path: str, tool_context: ToolContext) -> Dict[str, Any]:
    """
    Segment a wound from an image using the wound segmentation model.
    
    Args:
        image_path: Path to the wound image.
        tool_context: The tool context from Google ADK.
    
    Returns:
        A dictionary with segmentation results including:
        - status: 'success' or 'error'
        - error_message: Error message if status is 'error'
        - wound_area_pixels: Number of pixels in the wound area
        - wound_percentage: Percentage of the image that is wound
        - segmentation_image_path: Path to the segmented image
    """
    logger.info(f"Segmenting wound from image: {image_path}")
    
    try:
        # Check if the image exists
        if not os.path.exists(image_path):
            return {
                "status": "error",
                "error_message": f"Image not found at path: {image_path}"
            }
        
        # Load the image
        img = cv2.imread(image_path)
        if img is None:
            return {
                "status": "error",
                "error_message": f"Failed to load image: {image_path}"
            }
        
        # Convert BGR to RGB
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Get segmentation mask
        mask = segmenter.segment(image_path)
        
        # Extract wound mask (channel 2)
        wound_mask = mask[..., 2]
        
        # Calculate wound area in pixels
        wound_area_pixels = np.sum(wound_mask > 0)
        
        # Calculate wound percentage
        total_pixels = wound_mask.shape[0] * wound_mask.shape[1]
        wound_percentage = (wound_area_pixels / total_pixels) * 100
        
        # Create visualization
        # Create a colored overlay for the wound
        overlay = img_rgb.copy()
        overlay[wound_mask > 0] = [255, 0, 0]  # Red overlay for wound
        
        # Blend the original image with the overlay
        alpha = 0.3  # Transparency factor
        segmented_img = cv2.addWeighted(img_rgb, 1 - alpha, overlay, alpha, 0)
        
        # Save the segmented image to a temporary file
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
            segmentation_image_path = tmp.name
            cv2.imwrite(segmentation_image_path, cv2.cvtColor(segmented_img, cv2.COLOR_RGB2BGR))
        
        # Save the segmentation image as an artifact in the tool context
        artifact_name = f"wound_segmentation_{os.path.basename(image_path)}"
        tool_context.save_artifact(artifact_name, segmentation_image_path)
        
        return {
            "status": "success",
            "wound_area_pixels": int(wound_area_pixels),
            "wound_percentage": float(wound_percentage),
            "segmentation_image_path": segmentation_image_path,
            "artifact_name": artifact_name
        }
    
    except Exception as e:
        logger.error(f"Error segmenting wound: {e}")
        return {
            "status": "error",
            "error_message": f"Error segmenting wound: {str(e)}"
        }
