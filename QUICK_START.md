# Guardian Gaze - Quick Start Guide

## 🚀 Get Up and Running in 5 Minutes

### Step 1: Prerequisites Check

Ensure you have:
- ✅ Python 3.11+ installed
- ✅ Git installed
- ✅ FFmpeg installed (for video processing)

```bash
# Check Python version
python --version  # Should be 3.11 or higher

# Check FFmpeg
ffmpeg -version
```

### Step 2: Setup Environment

```bash
# Navigate to project directory
cd "Guardian Gaze"

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Run setup script
python scripts/setup.py
```

### Step 3: Configure API Keys

```bash
# Copy environment template
cp .env.example .env

# Edit .env file and add your API keys
# REQUIRED:
#   - ANTHROPIC_API_KEY (for Claude) OR OPENAI_API_KEY (for GPT-4)
# OPTIONAL (for full functionality):
#   - TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN (for SMS/WhatsApp/Voice)
#   - SENDGRID_API_KEY (for Email)
```

**Minimum .env configuration:**
```env
ANTHROPIC_API_KEY=your_key_here
APP_ENV=development
DEBUG=true
LOG_LEVEL=INFO
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install all required packages (~50 dependencies).

### Step 5: Verify Installation

```bash
# Test imports
python -c "import cv2, anthropic, langchain, fastapi, streamlit; print('✅ All dependencies installed successfully!')"
```

### Step 6: Run the Application

```bash
# Start the main application
python main.py
```

You should see the Guardian Gaze banner and initialization logs.

## 📁 Project Structure Overview

```
Guardian Gaze/
├── src/
│   ├── agents/          # AI agents (implement these next)
│   ├── core/            # Video processing, orchestration
│   ├── models/          # Data models (Incident, Report, etc.)
│   ├── integrations/    # External APIs (VLM, Twilio, SendGrid)
│   ├── config/          # Configuration management
│   └── utils/           # Logging, helpers
├── tests/               # Test suite
├── docs/                # Documentation
├── data/                # Data storage (videos, frames, incidents)
├── logs/                # Application logs
└── main.py              # Entry point
```

## 🎯 What Works Now

✅ **Configuration Management** - Environment-based settings
✅ **Logging System** - Structured logging with multiple outputs
✅ **Data Models** - Type-safe Pydantic models for incidents and reports
✅ **Video Processing** - Frame extraction from videos
✅ **Base Agent Framework** - Foundation for AI agents

## 🔨 What to Build Next

The architecture is ready. Now implement the agents:

### 1. Monitoring Agent
- Integrate VLM (Claude/GPT-4 Vision)
- Analyze frames for incidents
- Initial classification

### 2. Qualification Agent
- Multi-frame validation
- Severity scoring (0-100)
- False positive reduction

### 3. Synopsis Agent
- Generate structured reports
- Format for different channels

### 4. Reporting Agent
- Send via Email/WhatsApp/SMS
- Track delivery status

## 📚 Key Files to Know

| File | Purpose |
|------|---------|
| `main.py` | Application entry point |
| `src/config/settings.py` | All configuration |
| `src/models/incident.py` | Incident data models |
| `src/models/reporting.py` | Reporting data models |
| `src/core/video_processor.py` | Video frame extraction |
| `src/agents/base_agent.py` | Base class for agents |
| `src/utils/logger.py` | Logging configuration |
| `.env` | Your API keys and settings |

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test
pytest tests/unit/test_video_processor.py -v
```

## 📖 Documentation

- **README.md** - Project overview
- **docs/ARCHITECTURE.md** - System architecture and design
- **docs/DEVELOPMENT.md** - Development guide and best practices
- **FOLDER_STRUCTURE.md** - Complete directory layout
- **PROJECT_SETUP_SUMMARY.md** - What's been built and next steps

## 🐛 Troubleshooting

### Issue: Import errors
**Solution**: Ensure virtual environment is activated and dependencies installed
```bash
pip install -r requirements.txt
```

### Issue: FFmpeg not found
**Solution**: Install FFmpeg
```bash
# Windows (using chocolatey)
choco install ffmpeg

# Mac
brew install ffmpeg

# Linux
sudo apt-get install ffmpeg
```

### Issue: API key errors
**Solution**: Check `.env` file has correct API keys
```bash
# Verify .env exists
ls .env

# Check it has your keys (don't commit this file!)
cat .env | grep API_KEY
```

### Issue: Module not found errors
**Solution**: Ensure you're in the project root and virtual environment is activated
```bash
# Check current directory
pwd

# Should show: .../Guardian Gaze

# Check virtual environment
which python  # Should point to venv/bin/python
```

## 💡 Development Tips

1. **Always activate virtual environment** before working
2. **Use the logger** instead of print statements
3. **Follow the existing code structure** when adding new features
4. **Write tests** for new functionality
5. **Update documentation** when making changes

## 🎓 Learning Path

1. **Understand the architecture** - Read `docs/ARCHITECTURE.md`
2. **Explore data models** - Check `src/models/`
3. **Review video processing** - See `src/core/video_processor.py`
4. **Study base agent** - Look at `src/agents/base_agent.py`
5. **Start implementing** - Begin with Monitoring Agent

## 📞 Next Steps

1. ✅ Setup complete
2. 📖 Read `docs/ARCHITECTURE.md` to understand the system
3. 🔨 Implement Monitoring Agent with VLM integration
4. 🧪 Write tests for your agent
5. 🚀 Continue with other agents

## 🎯 Quick Commands Reference

```bash
# Activate environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Run application
python main.py

# Run tests
pytest

# Code formatting
black src/
isort src/

# Type checking
mypy src/

# View logs
tail -f logs/guardian_gaze.log
```

---

**You're all set!** 🎉

The foundation is ready. Start building the agents and bring Guardian Gaze to life!

For detailed guidance, see `docs/DEVELOPMENT.md`
