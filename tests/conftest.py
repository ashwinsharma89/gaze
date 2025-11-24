"""
Pytest configuration and fixtures for Guardian Gaze tests.
"""

import os
from pathlib import Path
from typing import Generator

import pytest

# Set test environment
os.environ["APP_ENV"] = "testing"
os.environ["TEST_MODE"] = "true"


@pytest.fixture(scope="session")
def test_data_dir() -> Path:
    """Get test data directory."""
    return Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def test_videos_dir(test_data_dir: Path) -> Path:
    """Get test videos directory."""
    videos_dir = test_data_dir / "videos"
    videos_dir.mkdir(parents=True, exist_ok=True)
    return videos_dir


@pytest.fixture(scope="session")
def test_frames_dir(test_data_dir: Path) -> Path:
    """Get test frames directory."""
    frames_dir = test_data_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    return frames_dir


@pytest.fixture
def sample_video_path(test_videos_dir: Path) -> str:
    """Get path to sample test video."""
    # This would be a real test video file
    return str(test_videos_dir / "sample_elderly_care.mp4")


@pytest.fixture(autouse=True)
def cleanup_test_files() -> Generator:
    """Cleanup test files after each test."""
    yield
    # Cleanup logic here if needed
