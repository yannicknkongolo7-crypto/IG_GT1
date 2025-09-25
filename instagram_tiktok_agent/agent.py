import os
import json
import time
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import logging
from .instagram_scraper import InstagramScraper
from .image_processor import ImageProcessor
from .video_generator import TikTokVideoGenerator
from .credential_manager import CredentialManager

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class InstagramTikTokAgent:
    """
    Main agent that orchestrates the entire process of capturing Instagram content
    and converting it into TikTok-style videos.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the Instagram to TikTok agent.
        
        Args:
            config: Configuration dictionary with agent settings
        """
        # Load configuration
        self.config = config or self._load_default_config()
        
        # Initialize components
        self.scraper = InstagramScraper(
            headless=self.config.get('scraper', {}).get('headless', True),
            window_size=tuple(self.config.get('scraper', {}).get('window_size', [1080, 1920]))
        )
        
        self.image_processor = ImageProcessor(
            target_resolution=tuple(self.config.get('video', {}).get('resolution', [1080, 1920]))
        )
        
        self.video_generator = TikTokVideoGenerator(
            output_dir=self.config.get('video', {}).get('output_dir', 'videos'),
            resolution=tuple(self.config.get('video', {}).get('resolution', [1080, 1920])),
            fps=self.config.get('video', {}).get('fps', 30)
        )
        
        self.credential_manager = CredentialManager()
        
        # Create directories
        self._setup_directories()
        
        logger.info("Instagram TikTok Agent initialized")
    
    def _load_default_config(self) -> Dict:
        """Load default configuration."""
        return {
            "scraper": {
                "headless": True,
                "window_size": [1080, 1920],
                "wait_time": 2.0
            },
            "image_processing": {
                "processing_type": "blur_bg",
                "enhance_images": True
            },
            "video": {
                "resolution": [1080, 1920],
                "fps": 30,
                "output_dir": "videos",
                "default_duration": 3.0,
                "transition_duration": 0.5,
                "effects": ["zoom", "fade", "pan"],
                "transitions": ["crossfade", "slide", "zoom"]
            },
            "output": {
                "save_screenshots": True,
                "save_metadata": True,
                "cleanup_temp": True
            }
        }
    
    def _setup_directories(self):
        """Create necessary directories."""
        directories = [
            "screenshots",
            "screenshots/processed",
            "videos",
            "config",
            "logs"
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def capture_instagram_content(self, username: str, num_posts: int = 3, login_username: str = None) -> Dict[str, List[str]]:
        """
        Capture Instagram profile and posts screenshots.
        
        Args:
            username: Instagram username
            num_posts: Number of posts to capture
            login_username: Username to login with (if different from target)
            
        Returns:
            Dictionary with captured screenshot paths
        """
        logger.info(f"Starting Instagram content capture for @{username}")
        
        try:
            # Capture all content
            results = self.scraper.capture_all_content(username, num_posts, login_username)
            
            # Log results
            profile_count = len(results.get('profile', []))
            posts_count = len(results.get('posts', []))
            
            logger.info(f"Captured {profile_count} profile screenshots and {posts_count} post screenshots")
            
            return results
            
        except Exception as e:
            logger.error(f"Error capturing Instagram content: {e}")
            return {'profile': [], 'posts': []}
    
    def process_images(self, image_paths: List[str], 
                      processing_type: Optional[str] = None) -> List[str]:
        """
        Process captured images for video creation.
        
        Args:
            image_paths: List of image file paths
            processing_type: Type of processing to apply
            
        Returns:
            List of processed image paths
        """
        if not image_paths:
            logger.warning("No images to process")
            return []
        
        processing_type = processing_type or self.config.get('image_processing', {}).get('processing_type', 'blur_bg')
        
        logger.info(f"Processing {len(image_paths)} images with {processing_type} method")
        
        try:
            processed_paths = self.image_processor.process_screenshot_batch(
                image_paths, processing_type
            )
            
            logger.info(f"Successfully processed {len(processed_paths)} images")
            return processed_paths
            
        except Exception as e:
            logger.error(f"Error processing images: {e}")
            return image_paths  # Return original paths as fallback
    
    def generate_tiktok_video(self, image_paths: List[str], output_filename: str,
                             video_config: Optional[Dict] = None) -> str:
        """
        Generate TikTok-style video from processed images.
        
        Args:
            image_paths: List of processed image paths
            output_filename: Name for output video file
            video_config: Custom video configuration
            
        Returns:
            Path to generated video file
        """
        if not image_paths:
            logger.error("No images provided for video generation")
            return ""
        
        # Merge with default video config
        config = self.config.get('video', {}).copy()
        if video_config:
            config.update(video_config)
        
        logger.info(f"Generating TikTok video with {len(image_paths)} images")
        
        try:
            # Prepare video parameters
            num_images = len(image_paths)
            effects = config.get('effects', ['zoom']) * num_images
            effects = effects[:num_images]  # Trim to match image count
            
            transitions = config.get('transitions', ['crossfade']) * (num_images - 1)
            transitions = transitions[:num_images - 1]  # Trim for transitions
            
            durations = [config.get('default_duration', 3.0)] * num_images
            
            # Generate video
            video_path = self.video_generator.generate_video(
                image_paths=image_paths,
                output_filename=output_filename,
                effects=effects,
                transitions=transitions,
                durations=durations,
                background_music=config.get('background_music')
            )
            
            if video_path:
                logger.info(f"TikTok video generated successfully: {video_path}")
            else:
                logger.error("Failed to generate video")
            
            return video_path
            
        except Exception as e:
            logger.error(f"Error generating TikTok video: {e}")
            return ""
    
    def create_video_from_instagram(self, username: str, 
                                   num_posts: int = 3,
                                   output_filename: Optional[str] = None,
                                   processing_type: Optional[str] = None,
                                   video_config: Optional[Dict] = None,
                                   login_username: Optional[str] = None) -> Dict[str, any]:
        """
        Complete workflow: capture Instagram content and create TikTok video.
        
        Args:
            username: Instagram username
            num_posts: Number of posts to include
            output_filename: Custom output filename
            processing_type: Image processing method
            video_config: Custom video configuration
            
        Returns:
            Dictionary with results and file paths
        """
        # Generate output filename if not provided
        if not output_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"{username}_tiktok_{timestamp}.mp4"
        
        logger.info(f"Starting complete workflow for @{username}")
        
        workflow_results = {
            'username': username,
            'timestamp': datetime.now().isoformat(),
            'success': False,
            'screenshots': {'profile': [], 'posts': []},
            'processed_images': [],
            'video_path': '',
            'error': None
        }
        
        try:
            # Step 1: Capture Instagram content
            logger.info("Step 1: Capturing Instagram content...")
            screenshots = self.capture_instagram_content(username, num_posts, login_username)
            workflow_results['screenshots'] = screenshots
            
            # Combine all images
            all_images = screenshots.get('profile', []) + screenshots.get('posts', [])
            
            if not all_images:
                raise Exception("No screenshots were captured")
            
            # Step 2: Process images
            logger.info("Step 2: Processing images...")
            processed_images = self.process_images(all_images, processing_type)
            workflow_results['processed_images'] = processed_images
            
            if not processed_images:
                raise Exception("Image processing failed")
            
            # Step 3: Generate video
            logger.info("Step 3: Generating TikTok video...")
            video_path = self.generate_tiktok_video(
                processed_images, output_filename, video_config
            )
            workflow_results['video_path'] = video_path
            
            if not video_path or not os.path.exists(video_path):
                raise Exception("Video generation failed")
            
            # Mark as successful
            workflow_results['success'] = True
            
            # Save metadata
            if self.config.get('output', {}).get('save_metadata', True):
                self._save_workflow_metadata(workflow_results)
            
            # Cleanup temporary files
            if self.config.get('output', {}).get('cleanup_temp', True):
                self._cleanup_temporary_files(workflow_results)
            
            logger.info(f"Workflow completed successfully! Video saved: {video_path}")
            
        except Exception as e:
            error_msg = f"Workflow failed: {e}"
            logger.error(error_msg)
            workflow_results['error'] = str(e)
        
        return workflow_results
    
    def _save_workflow_metadata(self, results: Dict):
        """Save workflow metadata to JSON file."""
        try:
            metadata_dir = "logs"
            os.makedirs(metadata_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            metadata_path = os.path.join(metadata_dir, f"workflow_{timestamp}.json")
            
            with open(metadata_path, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            logger.info(f"Workflow metadata saved: {metadata_path}")
            
        except Exception as e:
            logger.warning(f"Failed to save metadata: {e}")
    
    def _cleanup_temporary_files(self, results: Dict):
        """Clean up temporary files but keep final outputs."""
        try:
            # Only cleanup if we have a successful video
            if not results.get('success') or not results.get('video_path'):
                return
            
            # Don't cleanup if explicitly disabled
            if not self.config.get('output', {}).get('save_screenshots', True):
                # Remove original screenshots but keep processed ones
                for img_path in results.get('screenshots', {}).get('profile', []):
                    if os.path.exists(img_path):
                        os.remove(img_path)
                
                for img_path in results.get('screenshots', {}).get('posts', []):
                    if os.path.exists(img_path):
                        os.remove(img_path)
                
                logger.info("Cleaned up original screenshots")
            
        except Exception as e:
            logger.warning(f"Cleanup failed: {e}")
    
    def create_multiple_videos(self, usernames: List[str], 
                              num_posts: int = 3,
                              processing_type: Optional[str] = None) -> List[Dict]:
        """
        Create TikTok videos for multiple Instagram accounts.
        
        Args:
            usernames: List of Instagram usernames
            num_posts: Number of posts per account
            processing_type: Image processing method
            
        Returns:
            List of workflow results for each username
        """
        logger.info(f"Starting batch processing for {len(usernames)} accounts")
        
        results = []
        
        for i, username in enumerate(usernames):
            logger.info(f"Processing account {i+1}/{len(usernames)}: @{username}")
            
            try:
                result = self.create_video_from_instagram(
                    username=username,
                    num_posts=num_posts,
                    processing_type=processing_type
                )
                results.append(result)
                
                # Add delay between accounts to be respectful
                if i < len(usernames) - 1:
                    time.sleep(5)
                
            except Exception as e:
                logger.error(f"Failed to process @{username}: {e}")
                results.append({
                    'username': username,
                    'success': False,
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
        
        successful = sum(1 for r in results if r.get('success', False))
        logger.info(f"Batch processing complete: {successful}/{len(usernames)} successful")
        
        return results
    
    def get_video_info(self, video_path: str) -> Dict:
        """
        Get information about a generated video.
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary with video information
        """
        try:
            if not os.path.exists(video_path):
                return {'error': 'Video file not found'}
            
            # Get basic file info
            file_stats = os.stat(video_path)
            
            info = {
                'path': video_path,
                'filename': os.path.basename(video_path),
                'size_bytes': file_stats.st_size,
                'size_mb': round(file_stats.st_size / (1024 * 1024), 2),
                'created': datetime.fromtimestamp(file_stats.st_ctime).isoformat(),
                'modified': datetime.fromtimestamp(file_stats.st_mtime).isoformat()
            }
            
            # Try to get video details using moviepy
            try:
                from moviepy.editor import VideoFileClip
                with VideoFileClip(video_path) as clip:
                    info.update({
                        'duration': round(clip.duration, 2),
                        'fps': clip.fps,
                        'resolution': f"{clip.w}x{clip.h}",
                        'has_audio': clip.audio is not None
                    })
            except:
                logger.warning("Could not extract video metadata")
            
            return info
            
        except Exception as e:
            return {'error': str(e)}
    
    def login_to_instagram(self, force_manual: bool = False, username: str = None) -> bool:
        """
        Login to Instagram with saved credentials or manual login.
        
        Args:
            force_manual: Skip saved credentials and force manual login
            username: Specific username to use for saved credentials
            
        Returns:
            True if login successful
        """
        return self.scraper.ensure_logged_in(username, force_manual)
    
    def save_instagram_credentials(self, username: str, password: str) -> bool:
        """
        Save Instagram login credentials securely.
        
        Args:
            username: Instagram username
            password: Instagram password
            
        Returns:
            True if saved successfully
        """
        return self.credential_manager.save_credentials(username, password)
    
    def list_saved_credentials(self) -> List[str]:
        """
        Get list of usernames with saved credentials.
        
        Returns:
            List of usernames
        """
        return self.credential_manager.list_saved_usernames()
    
    def delete_saved_credentials(self, username: str) -> bool:
        """
        Delete saved credentials for a username.
        
        Args:
            username: Username to delete credentials for
            
        Returns:
            True if deleted successfully
        """
        return self.credential_manager.delete_credentials(username)


if __name__ == "__main__":
    # Example usage
    agent = InstagramTikTokAgent()
    
    # Create video for a single account
    result = agent.create_video_from_instagram(
        username="instagram",  # Replace with actual username
        num_posts=2
    )
    
    print(f"Result: {result}")
    
    if result['success']:
        video_info = agent.get_video_info(result['video_path'])
        print(f"Video info: {video_info}")