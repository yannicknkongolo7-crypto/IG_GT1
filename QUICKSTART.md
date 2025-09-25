# Quick Start Guide

## 🚀 Getting Started

### 1. Test Your Setup
```bash
python test_setup.py
```

### 2. Login to Instagram (For Your Own Account)

#### Interactive Login Demo
```bash
python login_demo.py
```

#### Manual Login
```bash
python main.py --login
```

#### Login with Specific Username
```bash
python main.py --login --login-username yourusername
```

### 3. Create Your First TikTok Video

#### Public Account (No Login Required)
```bash
python main.py --username instagram --posts 3
```

#### Your Own Account (Requires Login)
```bash
python main.py --username yourusername --posts 5 --login-username yourusername
```

#### With Custom Settings
```bash
python main.py --username youraccount \
  --posts 5 \
  --duration 4 \
  --processing blur_bg \
  --effects zoom,fade,pan \
  --login-username youraccount
```

### 4. Batch Processing
Create a file called `usernames.txt`:
```
instagram
natgeo
nasa
yourfriend
```

Then run:
```bash
python main.py --batch usernames.txt --posts 2
```

### 5. Credential Management

#### List Saved Credentials
```bash
python main.py --list-credentials
```

#### Delete Saved Credentials
```bash
python main.py --delete-credentials username
```

## ⚙️ Configuration

### Create Custom Config
```bash
python main.py --create-config
```

Edit `config/config.json` to customize:
- Video resolution and quality
- Image processing methods
- Effects and transitions
- Output settings

## 📁 Output Files

Your videos will be saved in:
- `videos/` - Generated TikTok-style videos
- `screenshots/` - Original Instagram screenshots
- `screenshots/processed/` - Enhanced images
- `logs/` - Processing logs and metadata

## 🛠️ Advanced Usage

### Available Processing Methods
- `blur_bg` - Adds blurred background for vertical format
- `crop_center` - Crops to center and fits TikTok format
- `enhance_only` - Just enhances and resizes images

### Available Effects
- `zoom` - Smooth zoom effect
- `fade` - Fade in/out transitions
- `pan` - Panning movement
- `pulse` - Subtle pulsing effect
- `static` - No effect

### Command Line Options
```bash
python main.py --help
```

## 🔧 Troubleshooting

### Common Issues

1. **Chrome/Selenium Issues**
   - Make sure Chrome browser is installed
   - The script will auto-download ChromeDriver

2. **Instagram Access**
   - Some accounts may be private
   - Instagram may show login prompts
   - Consider using `--no-headless` to see what's happening

3. **Video Generation Issues**
   - Make sure you have enough disk space
   - Check `logs/` for detailed error messages

### Getting Help
- Check `logs/cli.log` for detailed logs
- Run with `--verbose` for more information
- Use `--no-headless` to see browser interactions

## 📝 Examples

### Create a 30-second video with custom timing
```bash
python main.py --username travel_account \
  --posts 10 \
  --duration 3 \
  --processing crop_center
```

### Batch process with custom settings
```bash
python main.py --batch my_accounts.txt \
  --posts 1 \
  --processing blur_bg \
  --effects pulse,zoom
```

### Run in visible browser mode (for debugging)
```bash
python main.py --username test_account \
  --no-headless \
  --verbose
```