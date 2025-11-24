"""
Base agent class for all Guardian Gaze agents.
Provides common functionality and interface.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID, uuid4

from src.config import settings
from src.utils import logger


class BaseAgent(ABC):
    """Base class for all agents in the system."""

    def __init__(self, agent_name: str) -> None:
        """
        Initialize base agent.

        Args:
            agent_name: Name of the agent
        """
        self.agent_name = agent_name
        self.agent_id = uuid4()
        self.logger = logger.bind(agent=agent_name, agent_id=str(self.agent_id))
        self.trace_enabled = settings.enable_reasoning_trace
        self.current_trace_id: Optional[UUID] = None

    def start_trace(self, operation: str) -> UUID:
        """
        Start a new reasoning trace.

        Args:
            operation: Operation being traced

        Returns:
            Trace ID
        """
        trace_id = uuid4()
        self.current_trace_id = trace_id

        if self.trace_enabled:
            self.logger.bind(
                trace_id=str(trace_id),
                agent_type=self.agent_name,
            ).debug(f"Starting trace for operation: {operation}")

        return trace_id

    def log_trace_step(
        self,
        step: str,
        message: str,
        extra_data: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Log a reasoning trace step.

        Args:
            step: Step name
            message: Log message
            extra_data: Additional data to log
        """
        if not self.trace_enabled or not self.current_trace_id:
            return

        log_data = {
            "trace_id": str(self.current_trace_id),
            "agent_type": self.agent_name,
            "step": step,
            "timestamp": datetime.utcnow().isoformat(),
        }

        if extra_data:
            log_data.update(extra_data)

        self.logger.bind(**log_data).debug(message)

    def end_trace(self, result: str = "success") -> None:
        """
        End the current reasoning trace.

        Args:
            result: Result of the operation (success/failure)
        """
        if self.trace_enabled and self.current_trace_id:
            self.logger.bind(
                trace_id=str(self.current_trace_id),
                agent_type=self.agent_name,
            ).debug(f"Trace completed with result: {result}")

        self.current_trace_id = None

    @abstractmethod
    async def process(self, *args: Any, **kwargs: Any) -> Any:
        """
        Main processing method for the agent.
        Must be implemented by subclasses.

        Args:
            *args: Positional arguments
            **kwargs: Keyword arguments

        Returns:
            Processing result
        """
        pass

    def log_info(self, message: str, **kwargs: Any) -> None:
        """Log info message."""
        self.logger.info(message, **kwargs)

    def log_warning(self, message: str, **kwargs: Any) -> None:
        """Log warning message."""
        self.logger.warning(message, **kwargs)

    def log_error(self, message: str, **kwargs: Any) -> None:
        """Log error message."""
        self.logger.error(message, **kwargs)

    def log_debug(self, message: str, **kwargs: Any) -> None:
        """Log debug message."""
        self.logger.debug(message, **kwargs)
