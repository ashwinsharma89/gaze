# Guardian Gaze - Folder Structure

## Complete Directory Layout

```
Guardian Gaze/
│
├── README.md                          # Project overview and quick start
├── FOLDER_STRUCTURE.md                # This file - complete directory layout
├── requirements.txt                   # Python dependencies
├── pyproject.toml                     # Project configuration and build settings
├── .env.example                       # Environment variables template
├── .gitignore                         # Git ignore rules
├── main.py                            # Main application entry point
│
├── src/                               # Source code
│   ├── __init__.py
│   │
│   ├── agents/                        # Agent modules
│   │   ├── __init__.py
│   │   ├── base_agent.py             # Base agent class with tracing
│   │   ├── monitoring_agent.py       # Video monitoring and incident detection
│   │   ├── qualification_agent.py    # Incident qualification and scoring
│   │   ├── synopsis_agent.py         # Synopsis generation
│   │   └── reporting_agent.py        # Multi-channel reporting
│   │
│   ├── core/                          # Core business logic
│   │   ├── __init__.py
│   │   ├── video_processor.py        # Video frame extraction
│   │   ├── audio_processor.py        # Audio extraction and analysis (bonus)
│   │   ├── incident_manager.py       # Incident lifecycle management
│   │   └── orchestrator.py           # LangGraph orchestration
│   │
│   ├── models/                        # Data models (Pydantic)
│   │   ├── __init__.py
│   │   ├── incident.py               # Incident-related models
│   │   ├── reporting.py              # Reporting models
│   │   └── agent_state.py            # Agent state models
│   │
│   ├── integrations/                  # External API integrations
│   │   ├── __init__.py
│   │   ├── vlm/                      # Vision-Language Models
│   │   │   ├── __init__.py
│   │   │   ├── base_vlm.py          # Base VLM interface
│   │   │   ├── anthropic_vlm.py     # Claude integration
│   │   │   └── openai_vlm.py        # GPT-4 Vision integration
│   │   │
│   │   ├── communication/            # Communication APIs
│   │   │   ├── __init__.py
│   │   │   ├── email_client.py      # SendGrid email
│   │   │   ├── sms_client.py        # Twilio SMS
│   │   │   ├── whatsapp_client.py   # Twilio WhatsApp
│   │   │   └── voice_client.py      # Twilio Voice (bonus)
│   │   │
│   │   └── storage/                  # Storage integrations
│   │       ├── __init__.py
│   │       ├── database.py          # PostgreSQL connection
│   │       └── cache.py             # Redis cache
│   │
│   ├── api/                           # FastAPI application
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI app instance
│   │   ├── routes/                   # API routes
│   │   │   ├── __init__.py
│   │   │   ├── video.py             # Video upload/processing endpoints
│   │   │   ├── incidents.py         # Incident management endpoints
│   │   │   ├── reports.py           # Reporting endpoints
│   │   │   └── health.py            # Health check endpoints
│   │   │
│   │   ├── middleware/               # API middleware
│   │   │   ├── __init__.py
│   │   │   ├── auth.py              # Authentication
│   │   │   └── logging.py           # Request logging
│   │   │
│   │   └── schemas/                  # API request/response schemas
│   │       ├── __init__.py
│   │       ├── video.py
│   │       ├── incident.py
│   │       └── report.py
│   │
│   ├── dashboard/                     # Streamlit dashboard
│   │   ├── __init__.py
│   │   ├── app.py                    # Main dashboard app
│   │   ├── pages/                    # Dashboard pages
│   │   │   ├── 1_incidents.py       # Incident monitoring
│   │   │   ├── 2_analytics.py       # Analytics and metrics
│   │   │   ├── 3_reasoning.py       # Reasoning traces
│   │   │   └── 4_settings.py        # System settings
│   │   │
│   │   └── components/               # Reusable UI components
│   │       ├── __init__.py
│   │       ├── incident_card.py
│   │       ├── metrics_panel.py
│   │       └── trace_viewer.py
│   │
│   ├── config/                        # Configuration management
│   │   ├── __init__.py
│   │   ├── settings.py               # Pydantic settings
│   │   └── templates/                # Message templates
│   │       ├── email_templates.py
│   │       ├── sms_templates.py
│   │       ├── whatsapp_templates.py
│   │       └── voice_scripts.py
│   │
│   └── utils/                         # Utility modules
│       ├── __init__.py
│       ├── logger.py                 # Logging configuration
│       ├── validators.py             # Input validation
│       ├── helpers.py                # Helper functions
│       └── metrics.py                # Prometheus metrics
│
├── tests/                             # Test suite
│   ├── __init__.py
│   ├── conftest.py                   # Pytest configuration
│   │
│   ├── unit/                         # Unit tests
│   │   ├── __init__.py
│   │   ├── test_video_processor.py
│   │   ├── test_agents.py
│   │   └── test_models.py
│   │
│   ├── integration/                  # Integration tests
│   │   ├── __init__.py
│   │   ├── test_api.py
│   │   ├── test_vlm_integration.py
│   │   └── test_reporting.py
│   │
│   ├── e2e/                          # End-to-end tests
│   │   ├── __init__.py
│   │   └── test_full_pipeline.py
│   │
│   └── fixtures/                     # Test fixtures
│       ├── videos/                   # Test video files
│       ├── frames/                   # Test frame images
│       └── data/                     # Test data files
│
├── data/                              # Data storage (gitignored)
│   ├── .gitkeep
│   ├── videos/                       # Uploaded videos
│   ├── frames/                       # Extracted frames
│   ├── incidents/                    # Incident data
│   └── reports/                      # Generated reports
│
├── logs/                              # Application logs (gitignored)
│   ├── .gitkeep
│   ├── guardian_gaze.log            # Main application log
│   ├── errors.log                   # Error log
│   ├── incidents.log                # Incident-specific log
│   └── reasoning_traces.log         # Agent reasoning traces
│
├── scripts/                           # Utility scripts
│   ├── init_db.py                   # Database initialization
│   ├── seed_data.py                 # Seed test data
│   ├── cleanup.py                   # Cleanup old data
│   └── benchmark.py                 # Performance benchmarking
│
├── docs/                              # Documentation
│   ├── ARCHITECTURE.md              # System architecture
│   ├── API.md                       # API documentation
│   ├── AGENTS.md                    # Agent design documentation
│   ├── DEPLOYMENT.md                # Deployment guide
│   ├── DEVELOPMENT.md               # Development guide
│   └── images/                      # Documentation images
│
├── deployment/                        # Deployment configurations
│   ├── docker/                      # Docker configurations
│   │   ├── Dockerfile
│   │   ├── docker-compose.yml
│   │   └── .dockerignore
│   │
│   ├── kubernetes/                  # Kubernetes manifests
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   └── configmap.yaml
│   │
│   └── terraform/                   # Infrastructure as Code
│       ├── main.tf
│       ├── variables.tf
│       └── outputs.tf
│
└── notebooks/                         # Jupyter notebooks (optional)
    ├── exploration.ipynb            # Data exploration
    ├── model_testing.ipynb          # VLM testing
    └── performance_analysis.ipynb   # Performance analysis
```

## Key Directories Explained

### `/src` - Source Code
Main application code organized by functionality:
- **agents/**: Autonomous agents (monitoring, qualification, synopsis, reporting)
- **core/**: Core business logic (video processing, orchestration)
- **models/**: Pydantic data models
- **integrations/**: External API clients (VLMs, communication, storage)
- **api/**: FastAPI REST API
- **dashboard/**: Streamlit monitoring dashboard
- **config/**: Configuration and templates
- **utils/**: Shared utilities

### `/tests` - Test Suite
Comprehensive testing:
- **unit/**: Unit tests for individual components
- **integration/**: Integration tests for API and external services
- **e2e/**: End-to-end pipeline tests
- **fixtures/**: Test data and sample videos

### `/data` - Data Storage
Runtime data (gitignored):
- **videos/**: Uploaded video files
- **frames/**: Extracted video frames
- **incidents/**: Incident records
- **reports/**: Generated reports

### `/logs` - Application Logs
Structured logging (gitignored):
- **guardian_gaze.log**: Main application log
- **errors.log**: Error-only log
- **incidents.log**: Incident-specific events
- **reasoning_traces.log**: Agent decision traces

### `/scripts` - Utility Scripts
Operational scripts:
- Database initialization
- Data seeding
- Cleanup tasks
- Benchmarking

### `/docs` - Documentation
Comprehensive documentation:
- Architecture design
- API reference
- Agent design
- Deployment guides

### `/deployment` - Deployment Configs
Production deployment:
- Docker containerization
- Kubernetes orchestration
- Terraform infrastructure

## File Naming Conventions

- **Python modules**: `snake_case.py`
- **Classes**: `PascalCase`
- **Functions/methods**: `snake_case`
- **Constants**: `UPPER_SNAKE_CASE`
- **Test files**: `test_*.py`
- **Config files**: `lowercase` or `kebab-case`

## Import Structure

```python
# Standard library
import os
from typing import List

# Third-party
import cv2
from pydantic import BaseModel

# Local application
from src.config import settings
from src.models import Incident
from src.utils import logger
```

## Module Organization Principles

1. **Separation of Concerns**: Each module has a single, well-defined responsibility
2. **Dependency Injection**: Dependencies passed explicitly, not imported globally
3. **Interface Abstraction**: Base classes define interfaces for implementations
4. **Configuration Externalization**: All config in environment variables
5. **Testability**: All modules designed for easy unit testing
