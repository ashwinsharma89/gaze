"""
Setup script for Guardian Gaze.
Creates necessary directories and initializes the system.
"""

import os
import sys
from pathlib import Path


def create_directories() -> None:
    """Create necessary directories for the application."""
    directories = [
        "data/videos",
        "data/frames",
        "data/incidents",
        "data/reports",
        "logs",
        "tests/fixtures/videos",
        "tests/fixtures/frames",
        "tests/fixtures/data",
    ]

    print("Creating directories...")
    for directory in directories:
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        print(f"  ✓ {directory}")


def check_environment() -> bool:
    """Check if .env file exists."""
    env_file = Path(".env")
    env_example = Path(".env.example")

    if not env_file.exists():
        if env_example.exists():
            print("\n⚠️  .env file not found!")
            print("Please copy .env.example to .env and configure your API keys:")
            print("  cp .env.example .env")
            return False
        else:
            print("\n⚠️  .env.example file not found!")
            return False

    return True


def check_python_version() -> bool:
    """Check if Python version is compatible."""
    required_version = (3, 11)
    current_version = sys.version_info[:2]

    if current_version < required_version:
        print(f"\n❌ Python {required_version[0]}.{required_version[1]}+ is required")
        print(f"   Current version: {current_version[0]}.{current_version[1]}")
        return False

    print(f"✓ Python version: {current_version[0]}.{current_version[1]}")
    return True


def main() -> None:
    """Main setup function."""
    print("=" * 60)
    print("Guardian Gaze - Setup Script")
    print("=" * 60)
    print()

    # Check Python version
    if not check_python_version():
        sys.exit(1)

    # Create directories
    create_directories()
    print()

    # Check environment
    env_ok = check_environment()
    print()

    # Summary
    print("=" * 60)
    print("Setup Summary")
    print("=" * 60)
    print("✓ Directories created")
    
    if env_ok:
        print("✓ Environment configured")
    else:
        print("⚠️  Environment needs configuration")

    print()
    print("Next steps:")
    if not env_ok:
        print("  1. Configure .env file with your API keys")
        print("  2. Install dependencies: pip install -r requirements.txt")
        print("  3. Run the application: python main.py")
    else:
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Run the application: python main.py")
    print()


if __name__ == "__main__":
    main()
