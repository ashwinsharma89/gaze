"""
Logging configuration for Guardian Gaze system.
Provides structured logging with observability support.
"""

import sys
from pathlib import Path
from typing import Any, Dict, Optional

from loguru import logger

from src.config import settings


class LoggerConfig:
    """Configure application logging."""

    def __init__(self) -> None:
        """Initialize logger configuration."""
        self.log_dir = Path("logs")
        self.log_dir.mkdir(exist_ok=True)
        self._configure_logger()

    def _configure_logger(self) -> None:
        """Configure loguru logger with appropriate handlers."""
        # Remove default handler
        logger.remove()

        # Console handler with color
        logger.add(
            sys.stderr,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level=settings.log_level,
            colorize=True,
        )

        # File handler for all logs
        logger.add(
            self.log_dir / "guardian_gaze.log",
            rotation="500 MB",
            retention="10 days",
            compression="zip",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="DEBUG",
            enqueue=True,
        )

        # File handler for errors only
        logger.add(
            self.log_dir / "errors.log",
            rotation="100 MB",
            retention="30 days",
            compression="zip",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="ERROR",
            enqueue=True,
        )

        # File handler for incident logs (special tracking)
        logger.add(
            self.log_dir / "incidents.log",
            rotation="100 MB",
            retention="90 days",
            compression="zip",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {extra[incident_id]} | {message}",
            level="INFO",
            filter=lambda record: "incident_id" in record["extra"],
            enqueue=True,
        )

        # File handler for agent reasoning traces
        if settings.enable_reasoning_trace:
            logger.add(
                self.log_dir / "reasoning_traces.log",
                rotation="200 MB",
                retention="30 days",
                compression="zip",
                format="{time:YYYY-MM-DD HH:mm:ss} | {extra[agent_type]} | {extra[trace_id]} | {message}",
                level="DEBUG",
                filter=lambda record: "trace_id" in record["extra"],
                enqueue=True,
            )

    @staticmethod
    def get_logger(name: str) -> Any:
        """
        Get a logger instance with the given name.

        Args:
            name: Logger name (typically __name__)

        Returns:
            Logger instance
        """
        return logger.bind(logger_name=name)

    @staticmethod
    def log_incident(
        incident_id: str,
        severity: str,
        message: str,
        extra_data: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Log incident-specific information.

        Args:
            incident_id: Unique incident identifier
            severity: Incident severity level
            message: Log message
            extra_data: Additional data to log
        """
        log_data = {"incident_id": incident_id, "severity": severity}
        if extra_data:
            log_data.update(extra_data)

        logger.bind(**log_data).info(message)

    @staticmethod
    def log_reasoning_trace(
        agent_type: str,
        trace_id: str,
        step: str,
        message: str,
        extra_data: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Log agent reasoning traces for observability.

        Args:
            agent_type: Type of agent (monitoring, synopsis, reporting)
            trace_id: Unique trace identifier
            step: Current reasoning step
            message: Log message
            extra_data: Additional data to log
        """
        log_data = {
            "agent_type": agent_type,
            "trace_id": trace_id,
            "step": step,
        }
        if extra_data:
            log_data.update(extra_data)

        logger.bind(**log_data).debug(message)


# Initialize logger configuration
logger_config = LoggerConfig()

# Export configured logger
app_logger = logger_config.get_logger(__name__)

__all__ = ["logger_config", "app_logger", "logger"]
