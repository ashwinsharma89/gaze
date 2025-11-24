"""
Guardian Gaze - Main Application Entry Point
AI-Powered Elderly Care Monitoring System
"""

import asyncio
import sys
from pathlib import Path

from src.config import settings
from src.utils import logger


def setup_environment() -> None:
    """Set up application environment."""
    # Create necessary directories
    directories = [
        settings.video_storage_path,
        settings.frame_storage_path,
        "logs",
        "data/incidents",
        "data/reports",
    ]

    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

    logger.info("Environment setup complete")


def display_banner() -> None:
    """Display application banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║                     GUARDIAN GAZE                             ║
    ║          AI-Powered Elderly Care Monitoring System            ║
    ║                                                               ║
    ║  Real-time Video Analytics | Agentic Reasoning | Multi-       ║
    ║  Channel Reporting | Incident Detection & Response            ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)
    print(f"    Version: 1.0.0")
    print(f"    Environment: {settings.app_env.upper()}")
    print(f"    Log Level: {settings.log_level}")
    print(f"    VLM Provider: {settings.vlm_provider.upper()}")
    print(f"    Reporting Channels: {', '.join(settings.reporting_channels_list)}")
    print()


async def main() -> None:
    """Main application entry point."""
    try:
        # Display banner
        display_banner()

        # Setup environment
        logger.info("Starting Guardian Gaze system...")
        setup_environment()

        # Validate configuration
        logger.info("Validating configuration...")
        
        if not settings.anthropic_api_key and not settings.openai_api_key:
            logger.error("No AI API keys configured. Please set ANTHROPIC_API_KEY or OPENAI_API_KEY")
            sys.exit(1)

        logger.info("Configuration validated successfully")

        # Initialize orchestrator
        from src.core.orchestrator import IncidentOrchestrator
        orchestrator = IncidentOrchestrator()
        logger.info("Incident Orchestrator initialized")
        
        # TODO: Initialize database connections
        logger.info("Database connections: Not yet implemented")
        
        # TODO: Start API server
        logger.info("API server: Not yet implemented")
        
        logger.info("=" * 60)
        logger.info("Guardian Gaze system started successfully!")
        logger.info("=" * 60)
        logger.info("")
        logger.info("Available commands:")
        logger.info("  - Run demo: python demo.py")
        logger.info("  - Run tests: pytest")
        logger.info("  - Start dashboard: streamlit run src/dashboard/app.py")
        logger.info("")
        logger.info("Press Ctrl+C to stop the system")
        logger.info("")

        # Keep the application running
        while True:
            await asyncio.sleep(1)

    except KeyboardInterrupt:
        logger.info("Shutdown signal received")
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)
    finally:
        logger.info("Guardian Gaze system stopped")


if __name__ == "__main__":
    asyncio.run(main())
