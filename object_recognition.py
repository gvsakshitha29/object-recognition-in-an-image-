import cv2
import numpy as np
import os
from tkinter import Tk, filedialog
import tkinter as tk

class ObjectRecognition:
    """Object Recognition using GrabCut segmentation """
    
    def __init__(self, image_path: str):
        self.image_path = image_path
        self.image = cv2.imread(image_path)
        if self.image is None:
            raise ValueError(f"Could not load image from {image_path}")
        self.original = self.image.copy()
        self.height, self.width = self.image.shape[:2]
        
    def grabcut_segmentation(self) -> np.ndarray:
        """GrabCut foreground extraction"""
        result = self.original.copy()
        
        # Define rectangle around the region of interest
        margin = max(10, min(self.width, self.height) // 15)
        rect = (margin, margin, self.width - 2*margin, self.height - 2*margin)
        
        # Ensure rectangle is valid
        if rect[2] <= 0 or rect[3] <= 0:
            print("Error: Image too small for GrabCut segmentation")
            return result
            
        # Create mask
        mask = np.zeros(self.image.shape[:2], np.uint8)
        
        # Temporary arrays used by grabCut
        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)
        
        try:
            # Apply GrabCut
            cv2.grabCut(self.image, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
            
            # Create mask where sure and likely foreground are set to 1
            mask2 = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')
            
            # Apply morphological operations to clean up mask
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            mask2 = cv2.morphologyEx(mask2, cv2.MORPH_CLOSE, kernel, iterations=2)
            mask2 = cv2.morphologyEx(mask2, cv2.MORPH_OPEN, kernel, iterations=1)
            
            # Find contours of foreground
            contours, _ = cv2.findContours(mask2, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Draw bounding boxes around detected objects
            detected_count = 0
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 500:  # Minimum area threshold
                    x, y, w, h = cv2.boundingRect(contour)
                    cv2.rectangle(result, (x, y), (x + w, y + h), (255, 165, 0), 2)
                    detected_count += 1
            
            print(f"GrabCut Segmentation: Found {detected_count} objects")
            
        except cv2.error as e:
            print(f"GrabCut error: {e}")
        
        return result


def browse_image() -> str:
    """Browse and select image file"""
    root = Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    print("\nOpening file browser...")
    file_path = filedialog.askopenfilename(
        title="Select an Image File",
        filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp *.tiff *.tif *.webp"), ("All Files", "*.*")]
    )
    root.destroy()
    return file_path


def main():
    """Main function - GrabCut segmentation only"""
    print("=" * 60)
    print("Object Recognition using GrabCut Segmentation")
    print("=" * 60)
    
    # Get image
    print("\nSelect an image:")
    image_path = browse_image()
    
    if not image_path:
        print("No image selected. Exiting...")
        return
    
    if not os.path.exists(image_path):
        print(f"Error: Image file not found at {image_path}")
        return
    
    try:
        # Process image
        obj_rec = ObjectRecognition(image_path)
        print(f"\nProcessing image: {obj_rec.width}x{obj_rec.height}")
        
        # Apply GrabCut segmentation
        result = obj_rec.grabcut_segmentation()
        
        # Show result
        cv2.imshow('GrabCut Segmentation Result - Press any key to close', result)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        
        print("\nDetection complete!")
        
    except Exception as e:
        print(f"\nError: {str(e)}")


if __name__ == "__main__":
    main()