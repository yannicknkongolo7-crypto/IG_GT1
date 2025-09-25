# Instagram to TikTok Video Agent

An automated agent that captures screenshots of Instagram profiles and posts, then converts them into TikTok-style videos with transitions and effects.

## Features

- 🔍 Automated Instagram screenshot capture
- 📱 TikTok-style video generation
- 🎬 Smooth transitions and effects
- ⚙️ Configurable settings
- 🖥️ Command-line interface

## Installation

1. Navigate to the project directory:
```bash
cd IG_GT1
```

2. The project already has a Python virtual environment set up with all dependencies installed.

3. Test your setup:
```bash
python test_setup.py
```

4. You're ready to go! The configuration is already set up in `config/config.json`.

## Usage

### Quick Start
```bash
# Run the demo to see it in action
python demo.py

# Create video for a single Instagram account
python main.py --username instagram --posts 3

# Show all available options
python main.py --help
```

### Advanced Usage
```bash
# Custom video settings
python main.py --username natgeo --posts 5 --duration 4 --processing blur_bg

# Batch process multiple accounts
python main.py --batch usernames.txt --posts 2

# Use custom effects and transitions
python main.py --username myaccount --effects zoom,fade,pan --duration 3
```

## Configuration

Edit `config/config.json` to customize:
- Video dimensions (TikTok format: 1080x1920)
- Transition effects
- Screenshot settings
- Output quality

## Project Structure

```
IG_GT1/
├── instagram_tiktok_agent/     # Main source code
├── screenshots/                # Captured screenshots
├── videos/                     # Generated videos
├── config/                     # Configuration files
└── main.py                     # Entry point
```

## Requirements

- Python 3.8+
- Chrome browser (for Selenium)
- Internet connection

## Disclaimer

This tool is for educational purposes. Please respect Instagram's Terms of Service and rate limits when using this tool.