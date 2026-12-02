import cv2
import matplotlib.pyplot as plt
from wound_segmenter import WoundSegmenter

def main():
    # Initialize the segmenter
    segmenter = WoundSegmenter()
    
    # Path to your image
    image_path = '/Users/puneet/Documents/Projects/wound_segmentation/example_images/Avulsion.png'
    
    try:
        # Load image using OpenCV
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not load image from {image_path}")
        
        # Convert BGR to RGB
        img = img[..., ::-1]  # Same as cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Get segmentation mask
        mask = segmenter.segment(image_path)
        
        # Split the mask into components
        wound_mask = mask[..., 2]  # Using the last channel as wound mask
        body_mask = mask[..., 1]   # Using middle channel as body mask
        bg_mask = mask[..., 0]     # Using first channel as background mask
        
        # Display results in a 3-panel figure
        fig, (ax1, ax2, ax3) = plt.subplots(nrows=1, ncols=3, figsize=(21, 7))
        
        # Original image
        ax1.imshow(img)
        ax1.set_title('Original Image', fontsize=24)
        ax1.axis('off')
        
        # Segmentation mask
        ax2.imshow(mask)
        ax2.set_title('Segmentation mask', fontsize=24)
        ax2.axis('off')
        
        # Semantic segmentation with contours
        ax3.imshow(img)
        ax3.contour(body_mask, colors='blue', linewidths=1)
        ax3.contour(wound_mask, colors='lime', linewidths=2)
        ax3.set_title('Semantic segmentation', fontsize=24)
        ax3.axis('off')
        
        plt.tight_layout()
        plt.show()
        
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main() 