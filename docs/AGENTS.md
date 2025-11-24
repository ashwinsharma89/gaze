# Guardian Gaze - Agent Design Documentation

## Overview

Guardian Gaze uses a multi-agent architecture where specialized AI agents work together to detect, qualify, summarize, and report incidents. Each agent has a specific responsibility and communicates through a shared state managed by LangGraph.

## Agent Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        LANGGRAPH ORCHESTRATOR                    │
│                     (State Management & Routing)                 │
└────────────────────────┬────────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┬───────────────┐
         │               │               │               │
         ▼               ▼               ▼               ▼
  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐
  │ MONITORING │  │QUALIFICATION│ │  SYNOPSIS  │  │ REPORTING  │
  │   AGENT    │  │   AGENT    │  │   AGENT    │  │   AGENT    │
  └────────────┘  └────────────┘  └────────────┘  └────────────┘
```

## 1. Monitoring Agent

### Purpose
Detect potential incidents from video frames using Vision-Language Models (VLMs).

### Responsibilities
- Process video frames sequentially
- Analyze each frame using VLM (Claude Sonnet 4 or GPT-4 Vision)
- Identify potential incidents
- Extract initial context and classification
- Generate confidence scores

### Input
- Video frames (extracted by VideoProcessor)
- Frame metadata (timestamp, frame number)

### Output
- List of `IncidentDetection` objects
- Each detection includes:
  - Incident type (fall, medical distress, etc.)
  - Confidence score (0.0 - 1.0)
  - Description
  - VLM raw response

### VLM Prompt Structure

```python
SYSTEM_PROMPT = """
You are an AI assistant specialized in elderly care monitoring. 
Your task is to analyze video frames and identify potential safety incidents.

Focus on detecting:
- Falls (person falling or on the ground)
- Medical distress (clutching chest, difficulty breathing)
- Unusual behavior (confusion, disorientation)
- Prolonged inactivity (not moving for extended period)
- Emergency situations

For each frame, provide:
1. Is there an incident? (yes/no)
2. If yes, what type of incident?
3. Confidence level (0-100)
4. Brief description of what you observe
5. Severity assessment (minor/moderate/major)

Be cautious but not overly sensitive. Normal activities like:
- Sitting down slowly
- Lying in bed
- Walking with a cane
...are NOT incidents unless there are clear signs of distress.
"""

USER_PROMPT = """
Analyze this video frame from an elderly care facility.
Timestamp: {timestamp}
Frame number: {frame_number}

Describe what you see and identify any potential safety incidents.
"""
```

### Implementation Pattern

```python
class MonitoringAgent(BaseAgent):
    def __init__(self, vlm_client: BaseVLM):
        super().__init__(agent_name="MonitoringAgent")
        self.vlm_client = vlm_client
    
    async def process(self, frames: List[VideoFrame]) -> List[IncidentDetection]:
        trace_id = self.start_trace("frame_analysis")
        detections = []
        
        for frame in frames:
            self.log_trace_step(
                "analyze_frame",
                f"Analyzing frame {frame.frame_number}",
                {"frame_id": str(frame.frame_id)}
            )
            
            # Analyze frame with VLM
            result = await self.vlm_client.analyze_frame(
                frame_path=frame.file_path,
                prompt=self._build_prompt(frame)
            )
            
            # Parse VLM response
            if result.get("incident_detected"):
                detection = IncidentDetection(
                    frame_id=frame.frame_id,
                    incident_type=result["incident_type"],
                    confidence=result["confidence"],
                    description=result["description"],
                    vlm_response=result
                )
                detections.append(detection)
                
                self.log_trace_step(
                    "incident_detected",
                    f"Incident detected: {result['incident_type']}",
                    {"confidence": result["confidence"]}
                )
        
        self.end_trace("success")
        return detections
```

### Key Considerations
- **Rate Limiting**: VLM API calls are rate-limited
- **Cost Optimization**: Only analyze frames at specified FPS (default: 1 FPS)
- **Caching**: Cache VLM responses for identical frames
- **Error Handling**: Gracefully handle VLM API failures

---

## 2. Qualification Agent

### Purpose
Validate and qualify detected incidents to reduce false positives and assign severity scores.

### Responsibilities
- Multi-frame validation (confirm incident across multiple frames)
- Temporal analysis (track incident progression)
- Severity scoring (0-100 scale)
- False positive filtering
- Classification into Minor/Moderate/Major

### Input
- List of `IncidentDetection` from Monitoring Agent
- All video frames for context

### Output
- `IncidentQualification` object with:
  - Severity score (0-100)
  - Severity level (MINOR/MODERATE/MAJOR)
  - Confidence score
  - Reasoning explanation
  - Supporting frames
  - Is false positive flag

### Severity Scoring Logic

```python
SEVERITY_CRITERIA = {
    "fall": {
        "base_score": 80,  # Falls are serious
        "modifiers": {
            "person_on_ground": +10,
            "no_movement": +10,
            "head_impact": +10,
            "slow_descent": -20,  # Controlled sitting
            "getting_up_quickly": -30,  # Not a real fall
        }
    },
    "medical_distress": {
        "base_score": 85,
        "modifiers": {
            "clutching_chest": +10,
            "difficulty_breathing": +10,
            "calling_for_help": +5,
            "brief_moment": -20,
        }
    },
    "unusual_behavior": {
        "base_score": 40,
        "modifiers": {
            "prolonged_duration": +20,
            "dangerous_location": +15,
            "brief_moment": -10,
        }
    }
}
```

### Multi-Frame Validation

```python
async def validate_incident(
    self,
    detections: List[IncidentDetection],
    frames: List[VideoFrame]
) -> bool:
    """
    Validate incident across multiple frames.
    
    Rules:
    - Incident must appear in at least N consecutive frames
    - Confidence must be above threshold
    - Temporal consistency (incident progresses logically)
    """
    if len(detections) < settings.incident_multi_frame_validation:
        return False
    
    # Check temporal consistency
    incident_types = [d.incident_type for d in detections]
    if len(set(incident_types)) > 1:
        # Incident type changed - suspicious
        return False
    
    # Check confidence trend
    confidences = [d.confidence for d in detections]
    avg_confidence = sum(confidences) / len(confidences)
    
    return avg_confidence >= settings.incident_confidence_threshold
```

### Implementation Pattern

```python
class QualificationAgent(BaseAgent):
    async def process(
        self,
        detections: List[IncidentDetection],
        frames: List[VideoFrame]
    ) -> Optional[IncidentQualification]:
        trace_id = self.start_trace("incident_qualification")
        
        # Group detections by incident
        incident_groups = self._group_detections(detections)
        
        for group in incident_groups:
            # Validate incident
            is_valid = await self.validate_incident(group, frames)
            
            if not is_valid:
                self.log_trace_step(
                    "false_positive",
                    "Incident rejected as false positive"
                )
                continue
            
            # Calculate severity score
            severity_score = await self._calculate_severity(group, frames)
            
            # Determine severity level
            severity_level = self._get_severity_level(severity_score)
            
            # Generate reasoning
            reasoning = await self._generate_reasoning(group, frames)
            
            qualification = IncidentQualification(
                incident_id=uuid4(),
                severity_score=severity_score,
                severity_level=severity_level,
                incident_type=group[0].incident_type,
                confidence=self._calculate_confidence(group),
                reasoning=reasoning,
                supporting_frames=[d.frame_id for d in group]
            )
            
            self.log_trace_step(
                "qualification_complete",
                f"Incident qualified: {severity_level}",
                {"severity_score": severity_score}
            )
            
            self.end_trace("success")
            return qualification
        
        self.end_trace("no_valid_incidents")
        return None
```

---

## 3. Synopsis Agent

### Purpose
Generate structured, consistent incident reports tailored for different communication channels.

### Responsibilities
- Create comprehensive incident synopsis
- Format for different channels (Email, WhatsApp, SMS, Voice)
- Include relevant media (frames, audio)
- Generate recommended actions
- Maintain consistent structure

### Input
- `IncidentQualification` from Qualification Agent
- Video frames
- Audio segments (if available)

### Output
- `IncidentSynopsis` object with:
  - Title
  - Summary (concise)
  - Detailed description
  - Key observations
  - Recommended actions
  - Attached media

### Synopsis Template

```python
SYNOPSIS_TEMPLATE = {
    "title": "{incident_type} Detected - {severity_level} Severity",
    "summary": "A {severity_level} {incident_type} was detected at {timestamp}.",
    "detailed_description": """
    At {timestamp}, our monitoring system detected a {incident_type} incident.
    
    Severity: {severity_level} ({severity_score}/100)
    Confidence: {confidence}%
    Location: {location}
    Duration: {duration} seconds
    
    Observations:
    {observations}
    
    The incident was validated across {frame_count} frames to ensure accuracy.
    """,
    "recommended_actions": {
        "MAJOR": [
            "Call emergency services immediately",
            "Check on the individual in person",
            "Do not move the person if injury is suspected",
            "Stay with them until help arrives"
        ],
        "MODERATE": [
            "Check on the individual promptly",
            "Assess if medical attention is needed",
            "Document the incident",
            "Monitor for any changes"
        ],
        "MINOR": [
            "Check on the individual when convenient",
            "Document the incident for records",
            "Monitor for patterns"
        ]
    }
}
```

### Channel-Specific Formatting

```python
class SynopsisAgent(BaseAgent):
    def format_for_email(self, synopsis: IncidentSynopsis) -> ReportContent:
        """Detailed HTML email with images."""
        html_body = f"""
        <html>
        <body>
            <h1>{synopsis.title}</h1>
            <p><strong>Severity:</strong> {synopsis.severity_level}</p>
            <p><strong>Time:</strong> {synopsis.timestamp}</p>
            
            <h2>Summary</h2>
            <p>{synopsis.detailed_description}</p>
            
            <h2>Key Observations</h2>
            <ul>
                {''.join(f'<li>{obs}</li>' for obs in synopsis.key_observations)}
            </ul>
            
            <h2>Recommended Actions</h2>
            <ul>
                {''.join(f'<li>{action}</li>' for action in synopsis.recommended_actions)}
            </ul>
            
            <h2>Evidence</h2>
            <!-- Attached images -->
        </body>
        </html>
        """
        
        return ReportContent(
            channel=ReportingChannel.EMAIL,
            subject=synopsis.title,
            body=synopsis.summary,
            html_body=html_body,
            attachments=synopsis.attached_frames
        )
    
    def format_for_sms(self, synopsis: IncidentSynopsis) -> ReportContent:
        """Concise text-only message."""
        body = f"""
        ALERT: {synopsis.incident_type.upper()}
        Severity: {synopsis.severity_level}
        Time: {synopsis.timestamp.strftime('%H:%M')}
        
        {synopsis.summary}
        
        Action: {synopsis.recommended_actions[0]}
        
        Check email for details.
        """
        
        return ReportContent(
            channel=ReportingChannel.SMS,
            body=body[:160]  # SMS limit
        )
    
    def format_for_whatsapp(self, synopsis: IncidentSynopsis) -> ReportContent:
        """Rich message with key image."""
        body = f"""
        🚨 *{synopsis.title}*
        
        *Severity:* {synopsis.severity_level}
        *Time:* {synopsis.timestamp.strftime('%Y-%m-%d %H:%M:%S')}
        
        {synopsis.summary}
        
        *Key Observations:*
        {chr(10).join(f'• {obs}' for obs in synopsis.key_observations[:3])}
        
        *Recommended Actions:*
        {chr(10).join(f'• {action}' for action in synopsis.recommended_actions[:2])}
        """
        
        return ReportContent(
            channel=ReportingChannel.WHATSAPP,
            body=body,
            attachments=synopsis.attached_frames[:1]  # One key image
        )
```

---

## 4. Reporting Agent

### Purpose
Deliver incident reports through multiple communication channels with delivery tracking.

### Responsibilities
- Send reports via Email, WhatsApp, SMS, Voice
- Manage contact priorities
- Track delivery status
- Handle retries on failure
- Escalate based on severity

### Input
- `IncidentSynopsis` from Synopsis Agent
- Contact list
- Channel preferences

### Output
- `ReportingJob` with delivery status
- Individual `Report` objects per channel

### Delivery Logic

```python
class ReportingAgent(BaseAgent):
    async def process(
        self,
        synopsis: IncidentSynopsis,
        contacts: List[Contact]
    ) -> ReportingJob:
        trace_id = self.start_trace("multi_channel_reporting")
        
        job = ReportingJob(
            incident_id=synopsis.incident_id,
            severity_level=synopsis.severity_level
        )
        
        # Determine which contacts to notify based on severity
        target_contacts = self._select_contacts(
            contacts,
            synopsis.severity_level
        )
        
        # Create reports for each channel
        for contact in target_contacts:
            for channel in contact.preferred_channels:
                # Format content for channel
                content = await self._format_content(synopsis, channel)
                
                # Create report
                report = Report(
                    incident_id=synopsis.incident_id,
                    contact_id=contact.contact_id,
                    channel=channel,
                    content=content
                )
                
                # Send report
                success = await self._send_report(report)
                
                if success:
                    report.status = ReportStatus.SENT
                    job.sent_reports += 1
                else:
                    report.status = ReportStatus.FAILED
                    job.failed_reports += 1
                
                job.reports.append(report)
                
                self.log_trace_step(
                    "report_sent",
                    f"Report sent via {channel}",
                    {"contact": contact.name, "status": report.status}
                )
        
        self.end_trace("success")
        return job
    
    def _select_contacts(
        self,
        contacts: List[Contact],
        severity: IncidentSeverity
    ) -> List[Contact]:
        """Select contacts based on severity."""
        if severity == IncidentSeverity.MAJOR:
            # Notify everyone
            return contacts
        elif severity == IncidentSeverity.MODERATE:
            # Notify primary and secondary
            return [c for c in contacts if c.priority != ContactPriority.EMERGENCY]
        else:
            # Notify primary only
            return [c for c in contacts if c.priority == ContactPriority.PRIMARY]
```

### Channel Integrations

```python
async def _send_report(self, report: Report) -> bool:
    """Send report through appropriate channel."""
    try:
        if report.channel == ReportingChannel.EMAIL:
            return await self.email_client.send(
                to=report.contact.email,
                subject=report.content.subject,
                body=report.content.body,
                html=report.content.html_body,
                attachments=report.content.attachments
            )
        
        elif report.channel == ReportingChannel.SMS:
            return await self.sms_client.send(
                to=report.contact.phone,
                message=report.content.body
            )
        
        elif report.channel == ReportingChannel.WHATSAPP:
            return await self.whatsapp_client.send(
                to=report.contact.whatsapp,
                message=report.content.body,
                media=report.content.attachments
            )
        
        elif report.channel == ReportingChannel.VOICE_CALL:
            return await self.voice_client.call(
                to=report.contact.phone,
                script=report.content.body
            )
    
    except Exception as e:
        self.log_error(f"Failed to send report: {str(e)}")
        return False
```

---

## Agent Orchestration with LangGraph

### State Definition

```python
from typing import TypedDict, List
from langgraph.graph import StateGraph

class AgentState(TypedDict):
    video_path: str
    frames: List[VideoFrame]
    detections: List[IncidentDetection]
    qualification: Optional[IncidentQualification]
    synopsis: Optional[IncidentSynopsis]
    reports: List[Report]
    error: Optional[str]
```

### Workflow Graph

```python
def create_workflow() -> StateGraph:
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("monitor", monitoring_agent.process)
    workflow.add_node("qualify", qualification_agent.process)
    workflow.add_node("synopsis", synopsis_agent.process)
    workflow.add_node("report", reporting_agent.process)
    
    # Add edges
    workflow.add_edge("monitor", "qualify")
    workflow.add_conditional_edges(
        "qualify",
        should_continue,
        {
            "continue": "synopsis",
            "end": END
        }
    )
    workflow.add_edge("synopsis", "report")
    workflow.add_edge("report", END)
    
    workflow.set_entry_point("monitor")
    
    return workflow.compile()
```

---

## Observability

All agents log reasoning traces:

```python
# View in logs/reasoning_traces.log
2024-01-15 14:30:00 | MonitoringAgent | trace_123 | analyze_frame | Analyzing frame 45
2024-01-15 14:30:02 | MonitoringAgent | trace_123 | incident_detected | Fall detected (confidence: 0.92)
2024-01-15 14:30:05 | QualificationAgent | trace_123 | multi_frame_validation | Validating across 5 frames
2024-01-15 14:30:07 | QualificationAgent | trace_123 | severity_scoring | Severity: 85/100 (MAJOR)
2024-01-15 14:30:10 | SynopsisAgent | trace_123 | synopsis_generation | Generating synopsis
2024-01-15 14:30:12 | ReportingAgent | trace_123 | report_sent | Email sent to primary contact
```

---

## Performance Targets

- **Monitoring Agent**: < 2 seconds per frame
- **Qualification Agent**: < 5 seconds total
- **Synopsis Agent**: < 2 seconds
- **Reporting Agent**: < 3 seconds per channel
- **Total Pipeline**: < 30 seconds from video to alert

## Error Handling

All agents implement:
- Graceful degradation
- Retry logic with exponential backoff
- Detailed error logging
- Fallback mechanisms
