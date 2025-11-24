"""
Test VLM integration directly.
"""

import asyncio
from pathlib import Path

from src.config import settings
from src.integrations.vlm import AnthropicVLM


async def test_vlm():
    """Test VLM with a sample frame."""
    print("Testing VLM Integration...")
    print(f"API Key configured: {bool(settings.anthropic_api_key)}")
    print(f"Model: {settings.vlm_model}")
    print()
    
    # Find a test frame
    frame_dir = Path("data/frames")
    if not frame_dir.exists():
        print("No frames directory found. Run demo.py first to extract frames.")
        return
    
    # Find first frame
    frames = list(frame_dir.rglob("*.jpg"))
    if not frames:
        print("No frames found. Run demo.py first to extract frames.")
        return
    
    test_frame = str(frames[0])
    print(f"Testing with frame: {test_frame}")
    print()
    
    # Initialize VLM
    try:
        vlm = AnthropicVLM()
        print("✅ VLM client initialized")
    except Exception as e:
        print(f"❌ Failed to initialize VLM: {e}")
        return
    
    # Test analysis
    try:
        print("Analyzing frame...")
        response = await vlm.analyze_frame(
            frame_path=test_frame,
            timestamp=0.0,
            frame_number=0
        )
        
        print("\n✅ Analysis complete!")
        print(f"Incident detected: {response.incident_detected}")
        print(f"Confidence: {response.confidence}")
        print(f"Severity: {response.severity_estimate}")
        print(f"Description: {response.description[:200]}...")
        
    except Exception as e:
        print(f"\n❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_vlm())
