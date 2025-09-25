"""
Instagram to TikTok Video Agent

A comprehensive toolkit for capturing Instagram content and converting it into TikTok-style videos.
"""

from .agent import InstagramTikTokAgent
from .instagram_scraper import InstagramScraper
from .image_processor import ImageProcessor
from .video_generator import TikTokVideoGenerator
from .credential_manager import CredentialManager

__version__ = "1.0.0"
__author__ = "Instagram TikTok Agent"

# Main components available for import
__all__ = [
    'InstagramTikTokAgent',
    'InstagramScraper', 
    'ImageProcessor',
    'TikTokVideoGenerator',
    'CredentialManager'
]