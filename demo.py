#!/usr/bin/env python3
"""
Demo script showing how to use the Instagram TikTok Agent programmatically
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from instagram_tiktok_agent import InstagramTikTokAgent

def demo_single_account():
    """Demonstrate creating a video for a single account."""
    print("🎬 Demo: Single Account Video Creation")
    print("=" * 50)
    
    # Initialize the agent
    agent = InstagramTikTokAgent()
    
    # Create video for Instagram's official account
    result = agent.create_video_from_instagram(
        username="instagram",  # Using Instagram's official account as it's public
        num_posts=2,  # Just 2 posts to keep it quick
        processing_type="blur_bg",
        video_config={
            "effects": ["zoom", "fade"],
            "default_duration": 2.5
        }
    )
    
    # Check results
    if result['success']:
        print(f"\n✅ SUCCESS!")
        print(f"📁 Video saved: {result['video_path']}")
        
        # Get video info
        video_info = agent.get_video_info(result['video_path'])
        print(f"📊 Video details:")
        print(f"   • Size: {video_info.get('size_mb', 'Unknown')} MB")
        print(f"   • Duration: {video_info.get('duration', 'Unknown')} seconds")
        print(f"   • Resolution: {video_info.get('resolution', 'Unknown')}")
        
        return result['video_path']
    else:
        print(f"❌ FAILED: {result.get('error', 'Unknown error')}")
        return None

def demo_custom_processing():
    """Demonstrate different image processing methods."""
    print("\n🎨 Demo: Custom Image Processing")
    print("=" * 50)
    
    agent = InstagramTikTokAgent()
    
    processing_methods = ["blur_bg", "crop_center", "enhance_only"]
    
    for method in processing_methods:
        print(f"\n🔧 Testing {method} processing...")
        
        result = agent.create_video_from_instagram(
            username="natgeo",  # National Geographic has nice photos
            num_posts=1,  # Just one post for demo
            processing_type=method,
            output_filename=f"natgeo_{method}_demo.mp4"
        )
        
        if result['success']:
            print(f"✅ {method}: {result['video_path']}")
        else:
            print(f"❌ {method}: Failed")

def demo_batch_processing():
    """Demonstrate batch processing of multiple accounts."""
    print("\n📦 Demo: Batch Processing")
    print("=" * 50)
    
    agent = InstagramTikTokAgent()
    
    # List of popular public accounts
    usernames = ["instagram", "natgeo"]  # Keep it small for demo
    
    print(f"Processing {len(usernames)} accounts...")
    
    results = agent.create_multiple_videos(
        usernames=usernames,
        num_posts=1,  # Just one post each
        processing_type="blur_bg"
    )
    
    # Show results
    successful = [r for r in results if r.get('success')]
    failed = [r for r in results if not r.get('success')]
    
    print(f"\n📊 Batch Results:")
    print(f"   • Successful: {len(successful)}")
    print(f"   • Failed: {len(failed)}")
    
    for result in successful:
        print(f"   ✅ @{result['username']}: {result['video_path']}")

def main():
    """Run the demo."""
    print("🎬 INSTAGRAM TIKTOK AGENT DEMO")
    print("=" * 60)
    print("This demo will create TikTok-style videos from Instagram content.")
    print("Note: This uses public Instagram accounts for demonstration.")
    print("=" * 60)
    
    try:
        # Demo 1: Single account
        video_path = demo_single_account()
        
        if video_path and os.path.exists(video_path):
            print(f"\n🎉 Your first video is ready!")
            print(f"Open this file to view: {video_path}")
        
        # Demo 2: Custom processing (optional)
        answer = input("\n❓ Run custom processing demo? (y/N): ")
        if answer.lower() in ['y', 'yes']:
            demo_custom_processing()
        
        # Demo 3: Batch processing (optional)
        answer = input("\n❓ Run batch processing demo? (y/N): ")
        if answer.lower() in ['y', 'yes']:
            demo_batch_processing()
        
        print(f"\n🎉 Demo completed!")
        print(f"📁 Check the 'videos/' folder for your TikTok-style videos")
        print(f"📝 Check 'logs/' folder for processing details")
        
    except KeyboardInterrupt:
        print("\n⚠️  Demo cancelled by user")
    except Exception as e:
        print(f"\n💥 Demo error: {e}")
        print("Check the logs for more details.")

if __name__ == "__main__":
    main()