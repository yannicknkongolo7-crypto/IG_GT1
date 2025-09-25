import os
from typing import List, Tuple, Optional
import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import logging

logger = logging.getLogger(__name__)

class ImageProcessor:
    """
    Handles image processing for screenshot optimization and video preparation.
    """
    
    def __init__(self, target_resolution: Tuple[int, int] = (1080, 1920)):
        """
        Initialize the image processor.
        
        Args:
            target_resolution: Target resolution for TikTok format (width, height)
        """
        self.target_resolution = target_resolution
        self.processed_dir = "screenshots/processed"
        os.makedirs(self.processed_dir, exist_ok=True)
    
    def resize_for_tiktok(self, image_path: str, output_path: Optional[str] = None) -> str:
        """
        Resize image to TikTok format (9:16 aspect ratio).
        
        Args:
            image_path: Path to input image
            output_path: Path for output image (auto-generated if None)
            
        Returns:
            Path to resized image
        """
        if output_path is None:
            filename = os.path.basename(image_path)
            name, ext = os.path.splitext(filename)
            output_path = os.path.join(self.processed_dir, f"{name}_tiktok{ext}")
        
        try:
            # Open image
            with Image.open(image_path) as img:
                # Convert to RGB if necessary
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Calculate scaling to fit TikTok dimensions
                original_width, original_height = img.size
                target_width, target_height = self.target_resolution
                
                # Calculate scale to fit the image within TikTok dimensions
                scale_width = target_width / original_width
                scale_height = target_height / original_height
                scale = min(scale_width, scale_height)
                
                # Calculate new dimensions
                new_width = int(original_width * scale)
                new_height = int(original_height * scale)
                
                # Resize image
                resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Create a new image with TikTok dimensions and paste the resized image
                final_img = Image.new('RGB', self.target_resolution, (0, 0, 0))
                
                # Calculate position to center the image
                x_offset = (target_width - new_width) // 2
                y_offset = (target_height - new_height) // 2
                
                final_img.paste(resized_img, (x_offset, y_offset))
                
                # Save processed image
                final_img.save(output_path, quality=95)
                logger.info(f"Resized image saved: {output_path}")
                
                return output_path
                
        except Exception as e:
            logger.error(f"Error resizing image {image_path}: {e}")
            return image_path
    
    def enhance_image(self, image_path: str, output_path: Optional[str] = None) -> str:
        """
        Enhance image with brightness, contrast, and sharpness adjustments.
        
        Args:
            image_path: Path to input image
            output_path: Path for output image (auto-generated if None)
            
        Returns:
            Path to enhanced image
        """
        if output_path is None:
            filename = os.path.basename(image_path)
            name, ext = os.path.splitext(filename)
            output_path = os.path.join(self.processed_dir, f"{name}_enhanced{ext}")
        
        try:
            with Image.open(image_path) as img:
                # Convert to RGB if necessary
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Enhance brightness (slightly brighter for better video quality)
                brightness_enhancer = ImageEnhance.Brightness(img)
                img = brightness_enhancer.enhance(1.1)
                
                # Enhance contrast
                contrast_enhancer = ImageEnhance.Contrast(img)
                img = contrast_enhancer.enhance(1.2)
                
                # Enhance sharpness
                sharpness_enhancer = ImageEnhance.Sharpness(img)
                img = sharpness_enhancer.enhance(1.1)
                
                # Enhance color saturation
                color_enhancer = ImageEnhance.Color(img)
                img = color_enhancer.enhance(1.1)
                
                # Save enhanced image
                img.save(output_path, quality=95)
                logger.info(f"Enhanced image saved: {output_path}")
                
                return output_path
                
        except Exception as e:
            logger.error(f"Error enhancing image {image_path}: {e}")
            return image_path
    
    def add_blur_background(self, image_path: str, blur_radius: int = 20, 
                           output_path: Optional[str] = None) -> str:
        """
        Add a blurred version of the image as background to fill TikTok dimensions.
        
        Args:
            image_path: Path to input image
            blur_radius: Blur intensity for background
            output_path: Path for output image
            
        Returns:
            Path to processed image
        """
        if output_path is None:
            filename = os.path.basename(image_path)
            name, ext = os.path.splitext(filename)
            output_path = os.path.join(self.processed_dir, f"{name}_blurred_bg{ext}")
        
        try:
            with Image.open(image_path) as img:
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                target_width, target_height = self.target_resolution
                
                # Create blurred background
                background = img.copy()
                background = background.resize(self.target_resolution, Image.Resampling.LANCZOS)
                background = background.filter(ImageFilter.GaussianBlur(radius=blur_radius))
                
                # Darken the background slightly
                background = ImageEnhance.Brightness(background).enhance(0.7)
                
                # Calculate scaling for the main image (maintain aspect ratio)
                original_width, original_height = img.size
                
                # Scale to fit within 80% of the target dimensions
                max_width = int(target_width * 0.8)
                max_height = int(target_height * 0.8)
                
                scale_width = max_width / original_width
                scale_height = max_height / original_height
                scale = min(scale_width, scale_height)
                
                new_width = int(original_width * scale)
                new_height = int(original_height * scale)
                
                # Resize main image
                main_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Calculate position to center the main image
                x_offset = (target_width - new_width) // 2
                y_offset = (target_height - new_height) // 2
                
                # Paste main image on blurred background
                background.paste(main_img, (x_offset, y_offset))
                
                # Save the result
                background.save(output_path, quality=95)
                logger.info(f"Blur background image saved: {output_path}")
                
                return output_path
                
        except Exception as e:
            logger.error(f"Error adding blur background to {image_path}: {e}")
            return image_path
    
    def crop_to_focus_area(self, image_path: str, focus_type: str = "center", 
                          output_path: Optional[str] = None) -> str:
        """
        Crop image to focus on specific areas (useful for profile pics, posts).
        
        Args:
            image_path: Path to input image
            focus_type: Type of focus ("center", "top", "bottom", "smart")
            output_path: Path for output image
            
        Returns:
            Path to cropped image
        """
        if output_path is None:
            filename = os.path.basename(image_path)
            name, ext = os.path.splitext(filename)
            output_path = os.path.join(self.processed_dir, f"{name}_cropped_{focus_type}{ext}")
        
        try:
            with Image.open(image_path) as img:
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                width, height = img.size
                target_width, target_height = self.target_resolution
                
                # Calculate the aspect ratios
                img_aspect = width / height
                target_aspect = target_width / target_height
                
                if img_aspect > target_aspect:
                    # Image is wider - crop width
                    new_width = int(height * target_aspect)
                    if focus_type == "center":
                        left = (width - new_width) // 2
                    elif focus_type == "left":
                        left = 0
                    else:  # right
                        left = width - new_width
                    
                    cropped = img.crop((left, 0, left + new_width, height))
                else:
                    # Image is taller - crop height
                    new_height = int(width / target_aspect)
                    if focus_type == "center":
                        top = (height - new_height) // 2
                    elif focus_type == "top":
                        top = 0
                    else:  # bottom
                        top = height - new_height
                    
                    cropped = img.crop((0, top, width, top + new_height))
                
                # Resize to exact target dimensions
                final_img = cropped.resize(self.target_resolution, Image.Resampling.LANCZOS)
                
                # Save cropped image
                final_img.save(output_path, quality=95)
                logger.info(f"Cropped image saved: {output_path}")
                
                return output_path
                
        except Exception as e:
            logger.error(f"Error cropping image {image_path}: {e}")
            return image_path
    
    def process_screenshot_batch(self, image_paths: List[str], 
                                processing_type: str = "blur_bg") -> List[str]:
        """
        Process a batch of screenshots for video creation.
        
        Args:
            image_paths: List of image file paths
            processing_type: Type of processing ("blur_bg", "crop_center", "enhance_only")
            
        Returns:
            List of processed image paths
        """
        processed_paths = []
        
        for i, image_path in enumerate(image_paths):
            try:
                logger.info(f"Processing image {i+1}/{len(image_paths)}: {image_path}")
                
                if processing_type == "blur_bg":
                    # First enhance, then add blur background
                    enhanced_path = self.enhance_image(image_path)
                    processed_path = self.add_blur_background(enhanced_path)
                elif processing_type == "crop_center":
                    # Enhance and crop to center
                    enhanced_path = self.enhance_image(image_path)
                    processed_path = self.crop_to_focus_area(enhanced_path, "center")
                elif processing_type == "enhance_only":
                    # Just enhance and resize
                    enhanced_path = self.enhance_image(image_path)
                    processed_path = self.resize_for_tiktok(enhanced_path)
                else:
                    # Default to blur background
                    enhanced_path = self.enhance_image(image_path)
                    processed_path = self.add_blur_background(enhanced_path)
                
                processed_paths.append(processed_path)
                
            except Exception as e:
                logger.error(f"Error processing {image_path}: {e}")
                # Add original path as fallback
                processed_paths.append(image_path)
        
        logger.info(f"Processed {len(processed_paths)} images")
        return processed_paths
    
    def create_thumbnail(self, image_path: str, size: Tuple[int, int] = (320, 568)) -> str:
        """
        Create a thumbnail version of the image.
        
        Args:
            image_path: Path to input image
            size: Thumbnail size (width, height)
            
        Returns:
            Path to thumbnail image
        """
        filename = os.path.basename(image_path)
        name, ext = os.path.splitext(filename)
        thumbnail_path = os.path.join(self.processed_dir, f"{name}_thumb{ext}")
        
        try:
            with Image.open(image_path) as img:
                img.thumbnail(size, Image.Resampling.LANCZOS)
                img.save(thumbnail_path, quality=85)
                logger.info(f"Thumbnail created: {thumbnail_path}")
                return thumbnail_path
        except Exception as e:
            logger.error(f"Error creating thumbnail: {e}")
            return image_path


if __name__ == "__main__":
    # Example usage
    processor = ImageProcessor()
    
    # Test processing (you'll need actual image files for this to work)
    test_images = ["test1.jpg", "test2.jpg"]  # Replace with actual paths
    processed = processor.process_screenshot_batch(test_images, "blur_bg")
    print(f"Processed images: {processed}")