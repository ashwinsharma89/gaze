# Guardian Gaze - System Architecture

## Overview

Guardian Gaze is an enterprise-grade AI-powered monitoring system designed for elderly care. The system uses Vision-Language Models (VLMs), agentic reasoning, and multi-channel messaging to detect incidents in real-time and alert concerned parties.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        VIDEO INPUT LAYER                         │
│  (CCTV Feeds, Video Files, Real-time Streams)                   │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   VIDEO PROCESSING LAYER                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Frame        │  │ Audio        │  │ Metadata     │          │
│  │ Extraction   │  │ Extraction   │  │ Extraction   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      MONITORING AGENT                            │
│  ┌──────────────────────────────────────────────────────┐       │
│  │  VLM Analysis (Claude Sonnet 4 / GPT-4 Vision)       │       │
│  │  - Frame-by-frame incident detection                 │       │
│  │  - Context understanding                             │       │
│  │  - Initial classification                            │       │
│  └──────────────────────────────────────────────────────┘       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  QUALIFICATION AGENT                             │
│  ┌──────────────────────────────────────────────────────┐       │
│  │  Agentic Reasoning & Incident Scoring                │       │
│  │  - Multi-frame validation                            │       │
│  │  - Temporal analysis                                 │       │
│  │  - Severity scoring (0-100)                          │       │
│  │  - False positive reduction                          │       │
│  │  - Major/Moderate/Minor classification               │       │
│  └──────────────────────────────────────────────────────┘       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                     SYNOPSIS AGENT                               │
│  ┌──────────────────────────────────────────────────────┐       │
│  │  Structured Incident Report Generation               │       │
│  │  - Consistent synopsis format                        │       │
│  │  - Channel-specific formatting                       │       │
│  │  - Image/audio packaging                             │       │
│  │  - Recommended actions                               │       │
│  └──────────────────────────────────────────────────────┘       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    REPORTING AGENT                               │
│  ┌──────────────────────────────────────────────────────┐       │
│  │  Multi-Channel Message Delivery                      │       │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────┐│       │
│  │  │  Email   │ │ WhatsApp │ │   SMS    │ │  Voice  ││       │
│  │  │(SendGrid)│ │ (Twilio) │ │(Twilio)  │ │(Twilio) ││       │
│  │  └──────────┘ └──────────┘ └──────────┘ └─────────┘│       │
│  └──────────────────────────────────────────────────────┘       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  OBSERVABILITY LAYER                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Reasoning    │  │ Metrics      │  │ Dashboard    │          │
│  │ Traces       │  │ (Prometheus) │  │ (Streamlit)  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

## System Components

### 1. Video Processing Layer

**Purpose**: Ingest and process video inputs

**Components**:
- **Frame Extractor**: Extracts frames at configurable FPS (default: 1 FPS)
- **Audio Processor**: Extracts and analyzes audio for distress cues (optional)
- **Metadata Handler**: Captures timestamps, locations, and context

**Technologies**:
- OpenCV for video processing
- FFmpeg for format conversion
- Whisper for audio transcription (bonus feature)

### 2. Monitoring Agent

**Purpose**: Detect potential incidents using AI vision models

**Capabilities**:
- Frame-by-frame analysis using VLMs
- Incident type classification
- Initial confidence scoring
- Context extraction

**VLM Options**:
- **Claude Sonnet 4** (Primary): Best reasoning capabilities
- **GPT-4 Vision** (Alternative): Proven performance

**Prompt Engineering**:
- Elderly care context awareness
- Incident type taxonomy
- Confidence calibration

### 3. Qualification Agent

**Purpose**: Refine incident detection and reduce false positives

**Agentic Logic**:
- **Multi-frame Validation**: Validates incidents across multiple frames
- **Temporal Analysis**: Tracks incident progression over time
- **Severity Scoring**: 0-100 scale with thresholds
  - Minor: 0-40 (normal activities, slow movements)
  - Moderate: 41-70 (stumbling, unusual posture)
  - Major: 71-100 (falls, collapse, distress)
- **False Positive Filtering**: Distinguishes between incidents and normal behavior

**State Management**:
- Uses LangGraph for agent orchestration
- Maintains incident state across analysis steps
- Enables reasoning trace logging

### 4. Synopsis Agent

**Purpose**: Generate structured incident reports

**Output Format**:
```json
{
  "incident_id": "uuid",
  "title": "Fall Detected in Living Room",
  "summary": "Elderly person fell from standing position",
  "severity": "major",
  "timestamp": "2024-01-15T14:30:00Z",
  "key_observations": [...],
  "recommended_actions": [...],
  "attached_media": [...]
}
```

**Channel-Specific Formatting**:
- **Email**: Detailed HTML report with images
- **WhatsApp**: Concise text with key images
- **SMS**: Text-only alert with critical info
- **Voice**: TTS script for phone calls

### 5. Reporting Agent

**Purpose**: Deliver incident reports through multiple channels

**Channels**:
- **Email** (SendGrid): Full reports with attachments
- **WhatsApp** (Twilio): Media-rich messages
- **SMS** (Twilio): Text alerts
- **Voice Calls** (Twilio): Automated announcements (bonus)

**Features**:
- Contact priority management
- Retry logic with exponential backoff
- Delivery confirmation tracking
- Escalation workflows

### 6. Observability Layer

**Purpose**: Monitor system performance and agent reasoning

**Components**:
- **Reasoning Traces**: Detailed logs of agent decision-making
- **Metrics**: Prometheus metrics for performance monitoring
- **Dashboard**: Streamlit UI for real-time monitoring
- **Alerting**: Sentry for error tracking

## Data Flow

1. **Video Ingestion** → Video file uploaded or stream connected
2. **Frame Extraction** → Frames extracted at 1 FPS
3. **Incident Detection** → VLM analyzes each frame
4. **Qualification** → Agent validates and scores incident
5. **Synopsis Generation** → Structured report created
6. **Multi-Channel Reporting** → Reports sent via Email/WhatsApp/SMS
7. **Acknowledgment** → Delivery confirmed and tracked

## Technology Stack

### AI/ML
- **VLMs**: Claude Sonnet 4, GPT-4 Vision
- **Agent Framework**: LangGraph
- **Audio**: Whisper (optional)

### Backend
- **Language**: Python 3.11+
- **API Framework**: FastAPI
- **Async**: asyncio, aiohttp

### Data Storage
- **Database**: PostgreSQL (incidents, contacts, reports)
- **Cache**: Redis (temporary frames, state)
- **Files**: Local filesystem (frames, media)

### Communication
- **Email**: SendGrid
- **SMS/WhatsApp/Voice**: Twilio

### Observability
- **Logging**: Loguru
- **Metrics**: Prometheus
- **Tracing**: LangSmith
- **Errors**: Sentry
- **Dashboard**: Streamlit

### Video Processing
- **OpenCV**: Frame extraction
- **FFmpeg**: Video manipulation
- **Pillow**: Image processing

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Load Balancer (Nginx)                    │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
    ┌────────┐     ┌────────┐     ┌────────┐
    │ API    │     │ API    │     │ API    │
    │ Server │     │ Server │     │ Server │
    │   #1   │     │   #2   │     │   #3   │
    └────┬───┘     └────┬───┘     └────┬───┘
         │              │              │
         └──────────────┼──────────────┘
                        │
         ┌──────────────┼──────────────┐
         │              │              │
         ▼              ▼              ▼
    ┌────────┐    ┌─────────┐    ┌────────┐
    │ Postgres│   │  Redis  │    │ Object │
    │   DB    │   │  Cache  │    │ Storage│
    └─────────┘   └─────────┘    └────────┘
```

## Security Considerations

1. **API Keys**: Stored in environment variables, never committed
2. **Database**: Encrypted connections, strong passwords
3. **File Storage**: Temporary frames cleaned up after processing
4. **Communication**: TLS/SSL for all external API calls
5. **Access Control**: JWT-based authentication for API endpoints

## Scalability

- **Horizontal Scaling**: Multiple API server instances
- **Queue-based Processing**: Redis for job queuing
- **Async Processing**: Non-blocking I/O for video processing
- **Database Connection Pooling**: Efficient resource usage
- **CDN**: For serving static assets (dashboard)

## Performance Targets

- **Frame Extraction**: < 5 seconds for 20-second video
- **Incident Detection**: < 10 seconds per frame
- **Total Processing Time**: < 30 seconds from video to alert
- **False Positive Rate**: < 10% for major incidents
- **System Uptime**: 99.9%
