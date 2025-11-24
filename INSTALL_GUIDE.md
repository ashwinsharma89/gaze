# Guardian Gaze - Installation Guide

## Current Status

✅ Project structure created  
✅ `.env` file created  
🔄 Installing dependencies...

## Installation Steps

### 1. Install Core Dependencies (Currently Running)

```bash
pip install anthropic langchain langgraph pydantic pydantic-settings python-dotenv loguru opencv-python pillow numpy fastapi uvicorn streamlit
```

### 2. Configure API Keys

Edit `.env` file and add your Anthropic API key:

```env
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

**Get your API key from**: https://console.anthropic.com/

### 3. Verify Installation

```bash
python check_setup.py
```

### 4. Run System Test

```bash
python test_system.py
```

### 5. Run Demo

```bash
python demo.py
```

## Troubleshooting

### Issue: Pillow Installation Fails

If you're on Python 3.13, some packages may have compatibility issues. Solutions:

**Option 1: Install pre-built wheels**
```bash
pip install --upgrade pip
pip install pillow --only-binary :all:
```

**Option 2: Use Python 3.11 or 3.12**
```bash
# Download Python 3.11 from python.org
# Create new virtual environment
python3.11 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Issue: OpenCV Installation Fails

```bash
pip install opencv-python-headless
```

### Issue: FFmpeg Not Found

**Windows:**
```bash
# Using chocolatey
choco install ffmpeg

# Or download from: https://ffmpeg.org/download.html
```

## Minimal Installation (For Testing)

If you just want to test the core functionality:

```bash
pip install anthropic pydantic pydantic-settings python-dotenv loguru
```

This will allow you to:
- Test agent initialization
- Test configuration loading
- Test data models

## Next Steps After Installation

1. **Add API Key**: Edit `.env` and add `ANTHROPIC_API_KEY`
2. **Test System**: Run `python test_system.py`
3. **Try Demo**: Run `python demo.py`
4. **Process Video**: Follow examples in `NEXT_STEPS.md`

## Installation Progress

Check if dependencies are installed:

```bash
python -c "import anthropic; print('✅ Anthropic installed')"
python -c "import langchain; print('✅ LangChain installed')"
python -c "import langgraph; print('✅ LangGraph installed')"
python -c "import cv2; print('✅ OpenCV installed')"
python -c "import loguru; print('✅ Loguru installed')"
```

## Full Installation (All Features)

For complete functionality including communication APIs:

```bash
pip install -r requirements.txt
```

This includes:
- Twilio (SMS/WhatsApp)
- SendGrid (Email)
- PostgreSQL drivers
- Redis client
- Testing frameworks
- Code quality tools

**Note**: This may take 5-10 minutes to complete.
