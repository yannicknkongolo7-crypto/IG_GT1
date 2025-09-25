#!/usr/bin/env python3
"""
Instagram to TikTok Video Agent - Command Line Interface

Usage:
    python main.py --username <username> [options]
    python main.py --batch usernames.txt [options]
    python main.py --config [options]
"""

import os
import sys
import json
import argparse
from typing import List, Dict
import logging
from datetime import datetime

# Add the current directory to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from instagram_tiktok_agent import InstagramTikTokAgent

def setup_logging(level: str = "INFO"):
    """Setup logging configuration."""
    numeric_level = getattr(logging, level.upper(), None)
    if not isinstance(numeric_level, int):
        raise ValueError(f'Invalid log level: {level}')
    
    # Create logs directory
    os.makedirs("logs", exist_ok=True)
    
    # Setup logging
    logging.basicConfig(
        level=numeric_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("logs/cli.log"),
            logging.StreamHandler(sys.stdout)
        ]
    )

def load_config(config_path: str = None) -> Dict:
    """Load configuration from file."""
    if config_path is None:
        config_path = "config/config.json"
        
        # If config.json doesn't exist, try example config
        if not os.path.exists(config_path):
            config_path = "config/config.example.json"
    
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            print(f"✓ Loaded configuration from {config_path}")
            return config
        except Exception as e:
            print(f"✗ Error loading config from {config_path}: {e}")
            return {}
    else:
        print(f"✓ Using default configuration (no config file found)")
        return {}

def load_usernames_from_file(file_path: str) -> List[str]:
    """Load usernames from a text file (one per line)."""
    try:
        with open(file_path, 'r') as f:
            usernames = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        print(f"✓ Loaded {len(usernames)} usernames from {file_path}")
        return usernames
    except Exception as e:
        print(f"✗ Error loading usernames from {file_path}: {e}")
        return []

def print_results_summary(results: List[Dict]):
    """Print a summary of batch processing results."""
    successful = [r for r in results if r.get('success', False)]
    failed = [r for r in results if not r.get('success', False)]
    
    print("\n" + "="*60)
    print("BATCH PROCESSING SUMMARY")
    print("="*60)
    print(f"Total accounts processed: {len(results)}")
    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(failed)}")
    
    if successful:
        print(f"\n✓ SUCCESSFUL VIDEOS:")
        for result in successful:
            video_path = result.get('video_path', 'Unknown')
            username = result.get('username', 'Unknown')
            if os.path.exists(video_path):
                size_mb = round(os.path.getsize(video_path) / (1024*1024), 2)
                print(f"  • @{username} → {video_path} ({size_mb} MB)")
            else:
                print(f"  • @{username} → {video_path}")
    
    if failed:
        print(f"\n✗ FAILED ACCOUNTS:")
        for result in failed:
            username = result.get('username', 'Unknown')
            error = result.get('error', 'Unknown error')
            print(f"  • @{username}: {error}")
    
    print("="*60 + "\n")

def create_config_file():
    """Create a config.json file from the example."""
    example_path = "config/config.example.json"
    config_path = "config/config.json"
    
    if os.path.exists(config_path):
        print(f"Configuration file already exists at {config_path}")
        return
    
    if not os.path.exists(example_path):
        print(f"Example configuration not found at {example_path}")
        return
    
    try:
        # Copy example to config.json
        import shutil
        os.makedirs("config", exist_ok=True)
        shutil.copy(example_path, config_path)
        print(f"✓ Created configuration file at {config_path}")
        print("You can now edit this file to customize the settings.")
    except Exception as e:
        print(f"✗ Error creating config file: {e}")

def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="Instagram to TikTok Video Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create video for single account
  python main.py --username instagram --posts 3

  # Login to Instagram (save credentials)
  python main.py --login

  # Create video with login (for private accounts)
  python main.py --username myaccount --posts 3 --login-username myaccount

  # Batch process multiple accounts
  python main.py --batch usernames.txt --posts 2

  # Use custom processing and effects
  python main.py --username myaccount --processing blur_bg --duration 4 --effects zoom,fade

  # Manage credentials
  python main.py --list-credentials
  python main.py --delete-credentials username

  # Create configuration file
  python main.py --create-config
        """
    )
    
    # Main command arguments
    parser.add_argument('--username', '-u', type=str,
                       help='Instagram username to process')
    
    parser.add_argument('--batch', '-b', type=str,
                       help='Text file containing usernames (one per line)')
    
    parser.add_argument('--create-config', action='store_true',
                       help='Create a config.json file from the example')
    
    # Login options
    parser.add_argument('--login', action='store_true',
                       help='Login to Instagram (will prompt for credentials)')
    
    parser.add_argument('--login-username', type=str,
                       help='Username to login with (different from target username)')
    
    parser.add_argument('--force-login', action='store_true',
                       help='Force manual login (skip saved credentials)')
    
    parser.add_argument('--list-credentials', action='store_true',
                       help='List saved login credentials')
    
    parser.add_argument('--delete-credentials', type=str,
                       help='Delete saved credentials for username')
    
    # Video configuration
    parser.add_argument('--posts', '-p', type=int, default=3,
                       help='Number of posts to include (default: 3)')
    
    parser.add_argument('--duration', '-d', type=float, default=3.0,
                       help='Duration per image in seconds (default: 3.0)')
    
    parser.add_argument('--processing', type=str, 
                       choices=['blur_bg', 'crop_center', 'enhance_only'],
                       default='blur_bg',
                       help='Image processing method (default: blur_bg)')
    
    parser.add_argument('--effects', type=str,
                       help='Comma-separated list of effects (zoom,fade,pan,pulse)')
    
    parser.add_argument('--output', '-o', type=str,
                       help='Output filename (auto-generated if not specified)')
    
    # Configuration
    parser.add_argument('--config', '-c', type=str,
                       help='Path to configuration file')
    
    parser.add_argument('--headless', action='store_true',
                       help='Run browser in headless mode (overrides config)')
    
    parser.add_argument('--no-headless', action='store_true',
                       help='Run browser with GUI (overrides config)')
    
    # Logging
    parser.add_argument('--log-level', type=str, 
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       default='INFO',
                       help='Logging level (default: INFO)')
    
    parser.add_argument('--quiet', '-q', action='store_true',
                       help='Suppress non-error output')
    
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Verbose output')
    
    args = parser.parse_args()
    
    # Handle create-config command
    if args.create_config:
        create_config_file()
        return
    
    # Handle credential management commands
    if args.list_credentials or args.delete_credentials:
        config = load_config(args.config)
        agent = InstagramTikTokAgent(config)
        
        if args.list_credentials:
            usernames = agent.list_saved_credentials()
            if usernames:
                print("📝 Saved credentials for:")
                for username in usernames:
                    print(f"  • {username}")
            else:
                print("📝 No saved credentials found")
            return
        
        if args.delete_credentials:
            if agent.delete_saved_credentials(args.delete_credentials):
                print(f"✅ Deleted credentials for {args.delete_credentials}")
            else:
                print(f"❌ Failed to delete credentials for {args.delete_credentials}")
            return
    
    # Validate arguments
    if not args.username and not args.batch and not args.login:
        print("Error: Must specify --username, --batch, or --login")
        parser.print_help()
        sys.exit(1)
    
    # Setup logging
    log_level = 'DEBUG' if args.verbose else ('ERROR' if args.quiet else args.log_level)
    setup_logging(log_level)
    
    logger = logging.getLogger(__name__)
    
    try:
        # Load configuration
        config = load_config(args.config)
        
        # Override config with command line arguments
        if args.headless:
            config.setdefault('scraper', {})['headless'] = True
        elif args.no_headless:
            config.setdefault('scraper', {})['headless'] = False
        
        if args.processing:
            config.setdefault('image_processing', {})['processing_type'] = args.processing
        
        if args.duration != 3.0:
            config.setdefault('video', {})['default_duration'] = args.duration
        
        # Handle custom effects
        if args.effects:
            effects_list = [effect.strip() for effect in args.effects.split(',')]
            config.setdefault('video', {})['effects'] = effects_list
        
        # Initialize agent
        print("🚀 Initializing Instagram TikTok Agent...")
        agent = InstagramTikTokAgent(config)
        
        # Handle login-only command
        if args.login and not args.username and not args.batch:
            print("🔐 Instagram Login")
            if agent.login_to_instagram(force_manual=args.force_login, username=args.login_username):
                print("✅ Login successful! Credentials saved for future use.")
            else:
                print("❌ Login failed")
                sys.exit(1)
            return
        
        # Process single username
        if args.username:
            print(f"📸 Processing Instagram account: @{args.username}")
            
            result = agent.create_video_from_instagram(
                username=args.username,
                num_posts=args.posts,
                output_filename=args.output,
                processing_type=args.processing,
                login_username=args.login_username
            )
            
            if result['success']:
                video_path = result['video_path']
                video_info = agent.get_video_info(video_path)
                
                print(f"\n✅ SUCCESS! Video created:")
                print(f"   📁 Path: {video_path}")
                print(f"   📏 Size: {video_info.get('size_mb', 'Unknown')} MB")
                print(f"   ⏱️  Duration: {video_info.get('duration', 'Unknown')} seconds")
                print(f"   🎬 Resolution: {video_info.get('resolution', 'Unknown')}")
                
            else:
                print(f"\n❌ FAILED to create video for @{args.username}")
                print(f"   Error: {result.get('error', 'Unknown error')}")
                sys.exit(1)
        
        # Process batch of usernames
        elif args.batch:
            usernames = load_usernames_from_file(args.batch)
            
            if not usernames:
                print("No valid usernames found in batch file")
                sys.exit(1)
            
            print(f"📸 Processing {len(usernames)} Instagram accounts...")
            
            results = agent.create_multiple_videos(
                usernames=usernames,
                num_posts=args.posts,
                processing_type=args.processing
            )
            
            # Print results summary
            print_results_summary(results)
            
            # Exit with error code if any failed
            failed_count = sum(1 for r in results if not r.get('success', False))
            if failed_count > 0:
                sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n⚠️  Operation cancelled by user")
        sys.exit(1)
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"\n💥 Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()