"""
Debug test for Claude Sonnet 4.5 - Single frame analysis with detailed logging.
"""

import asyncio
import sys

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from src.integrations.vlm import AnthropicVLM
from src.config import settings
from src.utils import logger


async def main():
    """Test single frame with Sonnet 4.5."""
    
    print("=" * 70)
    print("CLAUDE SONNET 4.5 DEBUG TEST")
    print("=" * 70)
    print()
    print(f"Model: {settings.vlm_detailed_model}")
    print(f"Two-Stage: {settings.enable_two_stage_analysis}")
    print()
    
    # Initialize VLM
    print("Initializing VLM...")
    vlm = AnthropicVLM()
    print("✅ VLM initialized")
    print()
    
    # Test frame path (from video 1)
    frame_path = r"data\frames\test_frame.jpg"
    
    # Check if frame exists, if not use any available frame
    import os
    if not os.path.exists(frame_path):
        # Find any frame in data/frames
        frames_dir = "data/frames"
        if os.path.exists(frames_dir):
            for root, dirs, files in os.walk(frames_dir):
                for file in files:
                    if file.endswith('.jpg'):
                        frame_path = os.path.join(root, file)
                        print(f"Using frame: {frame_path}")
                        break
                if frame_path != r"data\frames\test_frame.jpg":
                    break
    
    if not os.path.exists(frame_path):
        print("❌ No frame found to test. Please run a video test first.")
        return
    
    print(f"Testing frame: {frame_path}")
    print("-" * 70)
    print()
    
    try:
        print("🔍 Analyzing frame...")
        response = await vlm.analyze_frame(
            frame_path=frame_path,
            timestamp=1.0,
            frame_number=1,
            context={"location": "Debug Test"}
        )
        
        print()
        print("=" * 70)
        print("✅ SUCCESS!")
        print("=" * 70)
        print()
        print(f"Incident Detected: {response.incident_detected}")
        print(f"Confidence: {response.confidence:.0%}")
        print(f"Severity: {response.severity_estimate}/100")
        print(f"Incident Type: {response.incident_type}")
        print(f"Movement Type: {response.movement_type}")
        print(f"Post-Event Behavior: {response.post_event_behavior}")
        print()
        print(f"Description: {response.description[:200]}...")
        print()
        
    except Exception as e:
        print()
        print("=" * 70)
        print("❌ ERROR!")
        print("=" * 70)
        print()
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        print()
        print("Full traceback:")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
