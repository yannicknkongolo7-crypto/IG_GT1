#!/usr/bin/env python3
"""
Login Demo for Instagram TikTok Agent
Shows how to login and save credentials
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from instagram_tiktok_agent import InstagramTikTokAgent

def main():
    print("🔐 INSTAGRAM LOGIN DEMO")
    print("=" * 50)
    print("This demo will help you login to Instagram and save your credentials.")
    print("Your credentials will be stored securely using your system's keyring.")
    print("=" * 50)
    
    try:
        # Initialize agent
        agent = InstagramTikTokAgent()
        
        # Check existing credentials
        saved_usernames = agent.list_saved_credentials()
        if saved_usernames:
            print(f"\n📝 Found saved credentials for: {', '.join(saved_usernames)}")
            use_existing = input("Use existing credentials? (y/N): ").lower()
            
            if use_existing in ['y', 'yes']:
                username = input(f"Which username to use ({', '.join(saved_usernames)}): ").strip()
                if username in saved_usernames:
                    print(f"🔐 Logging in with saved credentials for @{username}...")
                    if agent.login_to_instagram(username=username):
                        print("✅ Login successful!")
                        
                        # Ask if they want to create a video
                        create_video = input("\nCreate a video of your profile? (y/N): ").lower()
                        if create_video in ['y', 'yes']:
                            result = agent.create_video_from_instagram(
                                username=username,
                                num_posts=2,
                                login_username=username
                            )
                            
                            if result['success']:
                                print(f"\n🎉 Video created: {result['video_path']}")
                            else:
                                print(f"\n❌ Video creation failed: {result.get('error')}")
                        
                        return
                    else:
                        print("❌ Login failed with saved credentials")
        
        # Manual login
        print("\n🔐 Manual Instagram Login")
        print("This will open a browser window for you to login manually.")
        print("Your credentials can be saved securely for future use.")
        
        proceed = input("\nProceed with manual login? (y/N): ").lower()
        if proceed not in ['y', 'yes']:
            print("Login cancelled.")
            return
        
        # Perform login
        if agent.login_to_instagram(force_manual=True):
            print("\n✅ Login successful!")
            print("Your credentials have been saved securely.")
            
            # Ask for username to create video
            username = input("\nEnter your Instagram username to create a video: ").strip()
            if username:
                print(f"\n🎬 Creating TikTok video for @{username}...")
                
                result = agent.create_video_from_instagram(
                    username=username,
                    num_posts=3,
                    login_username=username
                )
                
                if result['success']:
                    print(f"\n🎉 SUCCESS! Your TikTok-style video is ready!")
                    print(f"📁 Video saved: {result['video_path']}")
                    
                    # Get video info
                    video_info = agent.get_video_info(result['video_path'])
                    print(f"📊 Video details:")
                    print(f"   • Size: {video_info.get('size_mb', 'Unknown')} MB")
                    print(f"   • Duration: {video_info.get('duration', 'Unknown')} seconds")
                    print(f"   • Resolution: {video_info.get('resolution', 'Unknown')}")
                else:
                    print(f"\n❌ Video creation failed: {result.get('error')}")
        else:
            print("\n❌ Login failed")
    
    except KeyboardInterrupt:
        print("\n⚠️ Demo cancelled by user")
    except Exception as e:
        print(f"\n💥 Demo error: {e}")

if __name__ == "__main__":
    main()