# Guardian Gaze - Development Guide

## Getting Started

### Prerequisites

- **Python**: 3.11 or higher
- **PostgreSQL**: 15+ (for production)
- **Redis**: 7+ (for caching)
- **FFmpeg**: Latest version (for video processing)
- **Git**: For version control

### Initial Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd guardian-gaze
```

2. **Create virtual environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Run setup script**
```bash
python scripts/setup.py
```

4. **Configure environment**
```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your API keys
# Required: ANTHROPIC_API_KEY or OPENAI_API_KEY
# Optional: TWILIO_*, SENDGRID_*, etc.
```

5. **Install dependencies**
```bash
pip install -r requirements.txt
```

6. **Verify installation**
```bash
python -c "import cv2, anthropic, langchain; print('All dependencies installed!')"
```

## Development Workflow

### Running the Application

**Main Application**
```bash
python main.py
```

**API Server (Development)**
```bash
uvicorn src.api.main:app --reload --port 8000
```

**Dashboard**
```bash
streamlit run src/dashboard/app.py
```

### Code Quality

**Format code with Black**
```bash
black src/ tests/
```

**Sort imports with isort**
```bash
isort src/ tests/
```

**Type checking with mypy**
```bash
mypy src/
```

**Linting with flake8**
```bash
flake8 src/ tests/
```

**Run all quality checks**
```bash
black src/ tests/ && isort src/ tests/ && mypy src/ && flake8 src/ tests/
```

### Testing

**Run all tests**
```bash
pytest
```

**Run with coverage**
```bash
pytest --cov=src --cov-report=html
```

**Run specific test file**
```bash
pytest tests/unit/test_video_processor.py
```

**Run specific test**
```bash
pytest tests/unit/test_video_processor.py::test_extract_frames
```

**Run tests in parallel**
```bash
pytest -n auto
```

## Project Structure

### Agent Development

Agents inherit from `BaseAgent` and implement the `process()` method:

```python
from src.agents.base_agent import BaseAgent
from typing import Any

class MyAgent(BaseAgent):
    def __init__(self):
        super().__init__(agent_name="MyAgent")
    
    async def process(self, *args: Any, **kwargs: Any) -> Any:
        # Start reasoning trace
        trace_id = self.start_trace("my_operation")
        
        try:
            # Log trace steps
            self.log_trace_step("step1", "Processing input")
            
            # Your logic here
            result = await self._do_work()
            
            self.log_trace_step("step2", "Work completed")
            self.end_trace("success")
            
            return result
            
        except Exception as e:
            self.log_error(f"Error: {str(e)}")
            self.end_trace("failure")
            raise
```

### Adding New Models

1. Create model in `src/models/`
2. Use Pydantic for validation
3. Add to `__init__.py`

```python
from pydantic import BaseModel, Field
from uuid import UUID, uuid4
from datetime import datetime

class MyModel(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

### Adding API Endpoints

1. Create route file in `src/api/routes/`
2. Define endpoints with FastAPI
3. Register in `src/api/main.py`

```python
from fastapi import APIRouter, HTTPException
from src.api.schemas.my_schema import MyRequest, MyResponse

router = APIRouter(prefix="/api/v1/myendpoint", tags=["myendpoint"])

@router.post("/", response_model=MyResponse)
async def create_item(request: MyRequest):
    # Your logic here
    return MyResponse(...)
```

### Adding External Integrations

1. Create client in `src/integrations/`
2. Implement base interface
3. Handle errors gracefully

```python
from typing import Optional
from src.utils import logger

class MyAPIClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.logger = logger.bind(component="MyAPIClient")
    
    async def call_api(self, data: dict) -> Optional[dict]:
        try:
            # API call logic
            response = await self._make_request(data)
            return response
        except Exception as e:
            self.logger.error(f"API call failed: {str(e)}")
            return None
```

## Configuration Management

### Environment Variables

All configuration is managed through environment variables defined in `.env`:

```python
from src.config import settings

# Access configuration
api_key = settings.anthropic_api_key
log_level = settings.log_level
frame_rate = settings.video_frame_rate
```

### Adding New Configuration

1. Add to `.env.example`
2. Add to `src/config/settings.py`
3. Add validation if needed

```python
class Settings(BaseSettings):
    my_new_setting: str = Field(default="default_value", alias="MY_NEW_SETTING")
    
    @field_validator("my_new_setting")
    @classmethod
    def validate_my_setting(cls, v: str) -> str:
        # Validation logic
        return v
```

## Logging

### Using the Logger

```python
from src.utils import logger

# Basic logging
logger.info("Processing started")
logger.warning("Low confidence score")
logger.error("Processing failed", exc_info=True)

# Structured logging
logger.bind(
    incident_id="123",
    severity="major"
).info("Incident detected")

# Incident-specific logging
from src.utils.logger import logger_config

logger_config.log_incident(
    incident_id="123",
    severity="major",
    message="Fall detected",
    extra_data={"location": "living_room"}
)

# Reasoning trace logging
logger_config.log_reasoning_trace(
    agent_type="monitoring",
    trace_id="456",
    step="frame_analysis",
    message="Analyzing frame for incidents"
)
```

### Log Files

- `logs/guardian_gaze.log` - All logs
- `logs/errors.log` - Errors only
- `logs/incidents.log` - Incident events
- `logs/reasoning_traces.log` - Agent reasoning

## Database

### Models (SQLAlchemy)

Create database models in `src/integrations/storage/models.py`:

```python
from sqlalchemy import Column, String, Integer, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class IncidentRecord(Base):
    __tablename__ = "incidents"
    
    id = Column(String, primary_key=True)
    severity = Column(String)
    status = Column(String)
    created_at = Column(DateTime)
```

### Migrations (Alembic)

```bash
# Create migration
alembic revision --autogenerate -m "Add incidents table"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Testing Best Practices

### Unit Tests

Test individual components in isolation:

```python
import pytest
from src.core.video_processor import VideoProcessor

@pytest.fixture
def video_processor():
    return VideoProcessor()

def test_extract_frames(video_processor, sample_video_path):
    frames, error = video_processor.extract_frames(sample_video_path)
    
    assert error is None
    assert len(frames) > 0
    assert frames[0].width > 0
```

### Integration Tests

Test component interactions:

```python
import pytest
from src.agents.monitoring_agent import MonitoringAgent

@pytest.mark.asyncio
async def test_monitoring_agent_integration():
    agent = MonitoringAgent()
    result = await agent.process(video_path="test.mp4")
    
    assert result is not None
    assert result.incidents_detected >= 0
```

### Mocking External APIs

```python
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_vlm_call():
    with patch('src.integrations.vlm.anthropic_vlm.AnthropicVLM.analyze_frame') as mock:
        mock.return_value = {"incident_detected": True}
        
        # Test code here
        result = await analyze_frame(frame)
        assert result["incident_detected"] is True
```

## Performance Optimization

### Async Processing

Use async/await for I/O operations:

```python
import asyncio

async def process_multiple_frames(frames):
    tasks = [process_frame(frame) for frame in frames]
    results = await asyncio.gather(*tasks)
    return results
```

### Caching

Use Redis for caching:

```python
from src.integrations.storage.cache import cache_client

# Set cache
await cache_client.set("key", "value", ttl=3600)

# Get cache
value = await cache_client.get("key")
```

### Connection Pooling

Database connections are pooled automatically via SQLAlchemy settings.

## Debugging

### Enable Debug Logging

```bash
# In .env
LOG_LEVEL=DEBUG
DEBUG=true
```

### Reasoning Traces

Enable detailed agent reasoning traces:

```bash
# In .env
ENABLE_REASONING_TRACE=true
```

View traces in `logs/reasoning_traces.log` or the dashboard.

### Interactive Debugging

```python
# Add breakpoint
import pdb; pdb.set_trace()

# Or use ipdb for better experience
import ipdb; ipdb.set_trace()
```

## Common Tasks

### Adding a New Agent

1. Create file in `src/agents/`
2. Inherit from `BaseAgent`
3. Implement `process()` method
4. Add to orchestrator

### Adding a New Communication Channel

1. Create client in `src/integrations/communication/`
2. Implement send method
3. Add to reporting agent
4. Update configuration

### Adding a New VLM Provider

1. Create provider in `src/integrations/vlm/`
2. Inherit from `BaseVLM`
3. Implement `analyze_frame()` method
4. Add to configuration

## Troubleshooting

### Video Processing Issues

- Ensure FFmpeg is installed and in PATH
- Check video format is supported
- Verify file permissions

### API Connection Issues

- Verify API keys in .env
- Check network connectivity
- Review rate limits

### Database Issues

- Ensure PostgreSQL is running
- Check connection string
- Verify database exists

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [Anthropic API Docs](https://docs.anthropic.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [OpenCV Documentation](https://docs.opencv.org/)

## Contributing

1. Create feature branch
2. Write tests
3. Ensure code quality checks pass
4. Submit pull request
5. Update documentation
