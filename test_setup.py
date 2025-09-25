#!/usr/bin/env python3
"""
Test script for the Instagram TikTok Agent
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all modules can be imported successfully."""
    print("Testing imports...")
    
    try:
        from instagram_tiktok_agent import InstagramTikTokAgent
        print("✓ InstagramTikTokAgent imported successfully")
        
        from instagram_tiktok_agent.instagram_scraper import InstagramScraper
        print("✓ InstagramScraper imported successfully")
        
        from instagram_tiktok_agent.image_processor import ImageProcessor
        print("✓ ImageProcessor imported successfully")
        
        from instagram_tiktok_agent.video_generator import TikTokVideoGenerator
        print("✓ TikTokVideoGenerator imported successfully")
        
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False

def test_agent_initialization():
    """Test agent initialization."""
    print("\nTesting agent initialization...")
    
    try:
        from instagram_tiktok_agent import InstagramTikTokAgent
        agent = InstagramTikTokAgent()
        print("✓ Agent initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Agent initialization failed: {e}")
        return False

def test_dependencies():
    """Test that all required dependencies are available."""
    print("\nTesting dependencies...")
    
    dependencies = [
        ('selenium', 'webdriver'),
        ('PIL', 'Image'),
        ('moviepy.editor', 'VideoFileClip'),
        ('cv2', None),
        ('numpy', None)
    ]
    
    all_good = True
    
    for package, submodule in dependencies:
        try:
            if submodule:
                exec(f"from {package} import {submodule}")
            else:
                exec(f"import {package}")
            print(f"✓ {package} available")
        except ImportError as e:
            print(f"✗ {package} not available: {e}")
            all_good = False
    
    return all_good

def test_directory_structure():
    """Test that required directories exist."""
    print("\nTesting directory structure...")
    
    required_dirs = [
        'instagram_tiktok_agent',
        'screenshots',
        'videos',
        'config'
    ]
    
    all_good = True
    
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✓ {directory}/ exists")
        else:
            print(f"✗ {directory}/ missing")
            all_good = False
    
    return all_good

def test_config_files():
    """Test that configuration files exist."""
    print("\nTesting configuration files...")
    
    config_files = [
        'config/config.json',
        'config/config.example.json',
        'requirements.txt'
    ]
    
    all_good = True
    
    for config_file in config_files:
        if os.path.exists(config_file):
            print(f"✓ {config_file} exists")
        else:
            print(f"✗ {config_file} missing")
            all_good = False
    
    return all_good

def main():
    """Run all tests."""
    print("=" * 50)
    print("INSTAGRAM TIKTOK AGENT - SYSTEM TEST")
    print("=" * 50)
    
    tests = [
        ("Dependencies", test_dependencies),
        ("Directory Structure", test_directory_structure),
        ("Config Files", test_config_files),
        ("Module Imports", test_imports),
        ("Agent Initialization", test_agent_initialization)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        if test_func():
            passed += 1
            print(f"✓ {test_name} PASSED")
        else:
            print(f"✗ {test_name} FAILED")
    
    print("\n" + "=" * 50)
    print(f"TEST RESULTS: {passed}/{total} tests passed")
    print("=" * 50)
    
    if passed == total:
        print("🎉 All tests passed! The agent is ready to use.")
        print("\nNext steps:")
        print("1. Run: python main.py --help")
        print("2. Try: python main.py --username instagram --posts 1")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())