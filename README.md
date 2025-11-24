# Guardian Gaze - AI-Powered Elderly Care Monitoring System

## Overview
Guardian Gaze is an enterprise-grade AI monitoring system designed to detect incidents in real-time and report them to concerned kin/authorities through multiple channels. The system uses Vision-Language Models (VLMs), agentic reasoning, and multi-channel messaging to ensure elderly safety.

## Key Features

### 1. Monitoring Agent
- **Video Processing & Frame Extraction**: Efficient processing of video inputs (10-20 sec clips)
- **AI-Powered Incident Detection**: Vision reasoning models identify negative incidents
- **Agentic Logic**: Reduces misreporting and differentiates between major/minor incidents

### 2. Synopsis Agent
- **Incident Synopsis Generation**: Structured synopsis with images and audio
- **Channel-Specific Formatting**: Fine-tuned for Email, WhatsApp, SMS

### 3. Reporting Agent
- **Multi-Channel Reporting**: Email, WhatsApp, SMS with appropriate media packaging
- **Real-Time Voice Integration**: Call announcements for immediate response
- **Audio Cue Integration**: Selective audio analysis for incident qualification

## Architecture

```
Guardian Gaze/
├── src/                          # Source code
│   ├── agents/                   # Agent modules
│   ├── core/                     # Core business logic
│   ├── integrations/             # External API integrations
│   ├── models/                   # Data models
│   └── utils/                    # Utilities
├── config/                       # Configuration files
├── data/                         # Data storage
├── tests/                        # Test suite
├── docs/                         # Documentation
└── deployment/                   # Deployment configs
```

## Tech Stack

- **AI/ML**: Claude Sonnet 4.5, GPT-4 Vision, Whisper
- **Agent Framework**: LangGraph
- **Video Processing**: OpenCV, FFmpeg
- **Communication**: Twilio (SMS, WhatsApp, Voice), SendGrid (Email)
- **Database**: PostgreSQL, Redis
- **Observability**: Custom logging, Streamlit dashboard
- **API Framework**: FastAPI

## Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- FFmpeg

### Installation

```bash
# Clone repository
git clone <repository-url>
cd guardian-gaze

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys and configuration

# Initialize database
python scripts/init_db.py

# Run the application
python main.py
```

## Configuration

See `config/README.md` for detailed configuration options.

## Documentation

- [Architecture Guide](docs/architecture.md)
- [Agent Design](docs/agents.md)
- [API Reference](docs/api.md)
- [Deployment Guide](docs/deployment.md)

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test suite
pytest tests/agents/test_monitoring_agent.py
```

## Observability

Access the monitoring dashboard:
```bash
streamlit run src/dashboard/app.py
```

## License

Proprietary - All Rights Reserved

## Support

For support, contact: support@guardiangaze.ai
