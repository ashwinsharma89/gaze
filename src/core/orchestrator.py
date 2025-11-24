"""
LangGraph Orchestrator - Coordinates all agents in the incident detection pipeline.
Manages state and workflow between Monitoring, Qualification, Synopsis, and Reporting agents.
"""

from typing import Any, Dict, List, Optional, TypedDict
from uuid import UUID, uuid4

from langgraph.graph import END, StateGraph

from src.agents import (
    MonitoringAgent,
    QualificationAgent,
    ReportingAgent,
    SynopsisAgent,
)
from src.config import settings
from src.core.video_processor import VideoProcessor
from src.models import (
    Contact,
    Incident,
    IncidentDetection,
    IncidentQualification,
    IncidentStatus,
    IncidentSynopsis,
    Report,
    VideoFrame,
    VideoProcessingJob,
)
from src.utils import logger


class AgentState(TypedDict, total=False):
    """State shared between agents in the workflow."""
    
    # Input
    video_path: str
    job_id: UUID
    context: Dict[str, Any]
    
    # Video processing
    frames: List[VideoFrame]
    
    # Monitoring agent
    detections: List[IncidentDetection]
    
    # Qualification agent
    qualification: Optional[IncidentQualification]
    
    # Synopsis agent
    synopsis: Optional[IncidentSynopsis]
    
    # Reporting agent
    reports: List[Report]
    contacts: List[Contact]
    
    # Incident record
    incident: Optional[Incident]
    
    # Error handling
    error: Optional[str]
    status: str


class IncidentOrchestrator:
    """
    Orchestrates the incident detection and reporting pipeline.
    
    Uses LangGraph to manage state and coordinate between agents:
    1. Video Processing → Extract frames
    2. Monitoring Agent → Detect incidents
    3. Qualification Agent → Validate and score
    4. Synopsis Agent → Generate reports
    5. Reporting Agent → Send notifications
    """
    
    def __init__(
        self,
        contacts: Optional[List[Contact]] = None
    ) -> None:
        """
        Initialize orchestrator.
        
        Args:
            contacts: List of contacts for reporting (can be set later)
        """
        self.logger = logger.bind(component="IncidentOrchestrator")
        
        # Initialize components
        self.video_processor = VideoProcessor()
        self.monitoring_agent = MonitoringAgent()
        self.qualification_agent = QualificationAgent()
        self.synopsis_agent = SynopsisAgent()
        self.reporting_agent = ReportingAgent()
        
        # Contacts for reporting
        self.contacts = contacts or []
        
        # Build workflow
        self.workflow = self._build_workflow()
        
        self.logger.info("Incident Orchestrator initialized")
    
    def _build_workflow(self) -> StateGraph:
        """Build LangGraph workflow."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("extract_frames", self._extract_frames_node)
        workflow.add_node("monitor", self._monitoring_node)
        workflow.add_node("qualify", self._qualification_node)
        workflow.add_node("synopsis", self._synopsis_node)
        workflow.add_node("report", self._reporting_node)
        
        # Define edges
        workflow.add_edge("extract_frames", "monitor")
        workflow.add_edge("monitor", "qualify")
        
        # Conditional edge after qualification
        workflow.add_conditional_edges(
            "qualify",
            self._should_continue_after_qualification,
            {
                "continue": "synopsis",
                "end": END
            }
        )
        
        workflow.add_edge("synopsis", "report")
        workflow.add_edge("report", END)
        
        # Set entry point
        workflow.set_entry_point("extract_frames")
        
        return workflow.compile()
    
    async def process_video(
        self,
        video_path: str,
        context: Optional[Dict[str, Any]] = None,
        contacts: Optional[List[Contact]] = None
    ) -> Incident:
        """
        Process video through the complete pipeline.
        
        Args:
            video_path: Path to video file
            context: Optional context information
            contacts: Optional contacts for this specific video
        
        Returns:
            Incident record with complete processing results
        """
        job_id = uuid4()
        
        self.logger.info(f"Starting video processing: {video_path} (job: {job_id})")
        
        # Initialize state
        initial_state: AgentState = {
            "video_path": video_path,
            "job_id": job_id,
            "context": context or {},
            "frames": [],
            "detections": [],
            "qualification": None,
            "synopsis": None,
            "reports": [],
            "contacts": contacts or self.contacts,
            "incident": None,
            "error": None,
            "status": "processing"
        }
        
        try:
            # Run workflow
            final_state = await self.workflow.ainvoke(initial_state)
            
            # Create incident record
            incident = self._create_incident_record(final_state)
            
            self.logger.info(
                f"Video processing complete: {incident.status} "
                f"(incident_id: {incident.incident_id})"
            )
            
            return incident
            
        except Exception as e:
            self.logger.error(f"Error processing video: {str(e)}", exc_info=True)
            
            # Create error incident
            incident = Incident(
                incident_id=job_id,
                video_id=job_id,
                status=IncidentStatus.DETECTED,
                metadata={"error": str(e), "video_path": video_path}
            )
            
            return incident
    
    # Node implementations
    
    async def _extract_frames_node(self, state: AgentState) -> AgentState:
        """Extract frames from video."""
        self.logger.info(f"Extracting frames from {state['video_path']}")
        
        # Get adaptive sampling setting from context or use processor default
        adaptive_sampling = state.get("context", {}).get("adaptive_sampling")
        time_window = state.get("context", {}).get("time_window")
        
        frames, error = self.video_processor.extract_frames(
            video_path=state["video_path"],
            job_id=state["job_id"],
            adaptive_sampling=adaptive_sampling,
            time_window=time_window
        )
        
        if error:
            state["error"] = error
            state["status"] = "failed"
        else:
            state["frames"] = frames
            state["status"] = "frames_extracted"
        
        return state
    
    async def _monitoring_node(self, state: AgentState) -> AgentState:
        """Run monitoring agent."""
        self.logger.info("Running monitoring agent")
        
        if not state["frames"]:
            state["error"] = "No frames to analyze"
            return state
        
        detections = await self.monitoring_agent.process(
            frames=state["frames"],
            context=state.get("context")
        )
        
        state["detections"] = detections
        state["status"] = "monitored"
        
        return state
    
    async def _qualification_node(self, state: AgentState) -> AgentState:
        """Run qualification agent."""
        self.logger.info("Running qualification agent")
        
        qualification = await self.qualification_agent.process(
            detections=state["detections"],
            frames=state["frames"],
            context=state.get("context")
        )
        
        state["qualification"] = qualification
        state["status"] = "qualified" if qualification else "no_incident"
        
        return state
    
    async def _synopsis_node(self, state: AgentState) -> AgentState:
        """Run synopsis agent."""
        self.logger.info("Running synopsis agent")
        
        if not state["qualification"]:
            state["error"] = "No qualification to generate synopsis from"
            return state
        
        synopsis = await self.synopsis_agent.process(
            qualification=state["qualification"],
            frames=state["frames"],
            context=state.get("context")
        )
        
        state["synopsis"] = synopsis
        state["status"] = "synopsis_generated"
        
        return state
    
    async def _reporting_node(self, state: AgentState) -> AgentState:
        """Run reporting agent."""
        self.logger.info("Running reporting agent")
        
        if not state["synopsis"]:
            state["error"] = "No synopsis to report"
            return state
        
        if not state.get("contacts"):
            self.logger.warning("No contacts configured for reporting")
            state["status"] = "completed_no_reports"
            return state
        
        job = await self.reporting_agent.process(
            synopsis=state["synopsis"],
            contacts=state["contacts"],
            context=state.get("context")
        )
        
        state["reports"] = job.reports
        state["status"] = "reported"
        
        return state
    
    # Conditional logic
    
    def _should_continue_after_qualification(self, state: AgentState) -> str:
        """Determine if workflow should continue after qualification."""
        if state.get("qualification") is None:
            # No valid incident detected
            return "end"
        
        # Continue to synopsis
        return "continue"
    
    # Helper methods
    
    def _create_incident_record(self, state: AgentState) -> Incident:
        """Create incident record from final state."""
        incident = Incident(
            incident_id=state.get("qualification").incident_id if state.get("qualification") else state["job_id"],
            video_id=state["job_id"],
            frames=state.get("frames", []),
            detections=state.get("detections", []),
            qualification=state.get("qualification"),
            synopsis=state.get("synopsis"),
            reported_channels=[
                r.channel.value for r in state.get("reports", [])
                if r.status.value == "sent"
            ],
            metadata={
                "video_path": state["video_path"],
                "context": state.get("context", {}),
                "status": state.get("status", "unknown")
            }
        )
        
        # Set status based on processing
        if state.get("error"):
            incident.status = IncidentStatus.DETECTED
        elif state.get("qualification"):
            if state.get("reports"):
                incident.status = IncidentStatus.REPORTED
                incident.reported_at = state.get("synopsis").created_at if state.get("synopsis") else None
            else:
                incident.status = IncidentStatus.QUALIFIED
            incident.qualified_at = state.get("qualification").qualified_at if state.get("qualification") else None
        else:
            incident.status = IncidentStatus.DETECTED
        
        return incident
    
    def set_contacts(self, contacts: List[Contact]) -> None:
        """Set contacts for reporting."""
        self.contacts = contacts
        self.logger.info(f"Updated contacts: {len(contacts)} contacts configured")
