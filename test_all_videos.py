"""
Comprehensive test of all videos in fixtures folder.
Generates comparison report with timing and analysis.
"""

import asyncio
import sys
import time
from pathlib import Path
from typing import Dict, Any, List

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from src.core.orchestrator import IncidentOrchestrator
from src.models import Contact, ContactPriority, ReportingChannel


async def analyze_video(video_path: str, video_name: str, orchestrator: IncidentOrchestrator) -> Dict[str, Any]:
    """Analyze a single video and return results."""
    
    print(f"\n{'='*70}")
    print(f"Processing: {video_name}")
    print(f"{'='*70}")
    
    start_time = time.time()
    
    try:
        incident = await orchestrator.process_video(
            video_path=video_path,
            context={
                "location": f"Test Room - {video_name}",
                "camera_id": f"TEST-CAM-{video_name}"
            }
        )
        
        processing_time = time.time() - start_time
        
        # Extract key information
        result = {
            "video_name": video_name,
            "video_path": video_path,
            "processing_time": processing_time,
            "incident_detected": incident.qualification is not None,
            "status": incident.status.value,
            "frames_analyzed": len(incident.frames),
            "detections": len(incident.detections),
        }
        
        if incident.qualification:
            result.update({
                "incident_type": incident.qualification.incident_type.value,
                "severity_level": incident.qualification.severity_level.value,
                "severity_score": incident.qualification.severity_score,
                "confidence": incident.qualification.confidence,
                "description": incident.qualification.reasoning[:200] + "..." if len(incident.qualification.reasoning) > 200 else incident.qualification.reasoning,
                "frames_with_incident": len(incident.qualification.supporting_frames),
            })
            
            if incident.synopsis:
                result.update({
                    "synopsis_title": incident.synopsis.title,
                    "key_observations": incident.synopsis.key_observations[:3],
                    "recommended_actions": incident.synopsis.recommended_actions[:2],
                    "attached_frames": len(incident.synopsis.attached_frames),
                })
        else:
            result.update({
                "incident_type": "none",
                "severity_level": "none",
                "severity_score": 0,
                "confidence": 0.0,
                "description": "No incident detected - normal activity",
                "frames_with_incident": 0,
            })
        
        print(f"✅ Completed in {processing_time:.1f}s")
        return result
        
    except Exception as e:
        processing_time = time.time() - start_time
        print(f"❌ Error: {str(e)}")
        return {
            "video_name": video_name,
            "video_path": video_path,
            "processing_time": processing_time,
            "error": str(e),
            "incident_detected": False,
            "status": "error",
        }


async def main():
    """Process all videos and generate comparison report."""
    
    videos_dir = Path(r"C:\Users\asharm08\OneDrive - dentsu\Desktop\windsurf\storage\Guardian Gaze\tests\fixtures\videos")
    
    # Find all video files
    video_files = list(videos_dir.glob("*.mp4")) + list(videos_dir.glob("*.avi"))
    video_files.sort()
    
    print("="*70)
    print("GUARDIAN GAZE - COMPREHENSIVE VIDEO ANALYSIS")
    print("="*70)
    print(f"\nFound {len(video_files)} videos to analyze")
    print(f"Video directory: {videos_dir}")
    print()
    
    # Setup contacts
    contacts = [
        Contact(
            name="Test Contact",
            priority=ContactPriority.PRIMARY,
            email="test@example.com",
            phone="+1234567890",
            preferred_channels=[ReportingChannel.EMAIL, ReportingChannel.SMS]
        )
    ]
    
    # Initialize orchestrator once
    print("🚀 Initializing orchestrator...")
    orchestrator = IncidentOrchestrator(contacts=contacts)
    print("✅ Orchestrator ready\n")
    
    # Process all videos
    results = []
    total_start = time.time()
    
    for video_file in video_files:
        result = await analyze_video(
            str(video_file),
            video_file.name,
            orchestrator
        )
        results.append(result)
    
    total_time = time.time() - total_start
    
    # Generate comparison report
    print("\n" + "="*70)
    print("COMPREHENSIVE COMPARISON REPORT")
    print("="*70)
    print()
    
    # Summary statistics
    incidents_detected = sum(1 for r in results if r.get("incident_detected", False))
    avg_processing_time = sum(r["processing_time"] for r in results) / len(results)
    
    print(f"📊 SUMMARY STATISTICS")
    print(f"{'─'*70}")
    print(f"Total Videos Analyzed: {len(results)}")
    print(f"Incidents Detected: {incidents_detected}")
    print(f"No Incidents: {len(results) - incidents_detected}")
    print(f"Total Processing Time: {total_time:.1f}s")
    print(f"Average Time per Video: {avg_processing_time:.1f}s")
    print()
    
    # Detailed table
    print(f"📋 DETAILED RESULTS TABLE")
    print(f"{'─'*70}")
    
    # Header
    print(f"{'Video':<10} {'Incident':<12} {'Severity':<10} {'Score':<7} {'Conf':<6} {'Time':<8} {'Frames':<8}")
    print(f"{'─'*70}")
    
    # Rows
    for r in results:
        video = r["video_name"][:9]
        incident = r.get("incident_type", "none")[:11]
        severity = r.get("severity_level", "none")[:9]
        score = f"{r.get('severity_score', 0)}/100"
        conf = f"{r.get('confidence', 0):.0%}"
        proc_time = f"{r['processing_time']:.1f}s"
        frames = f"{r.get('frames_analyzed', 0)}"
        
        print(f"{video:<10} {incident:<12} {severity:<10} {score:<7} {conf:<6} {proc_time:<8} {frames:<8}")
    
    print()
    
    # Detailed analysis for each video
    print(f"📝 DETAILED ANALYSIS")
    print(f"{'='*70}")
    
    for r in results:
        print(f"\n{'─'*70}")
        print(f"VIDEO: {r['video_name']}")
        print(f"{'─'*70}")
        print(f"Processing Time: {r['processing_time']:.1f} seconds")
        print(f"Frames Analyzed: {r.get('frames_analyzed', 0)}")
        print(f"Detections: {r.get('detections', 0)}")
        print()
        
        if r.get("incident_detected"):
            print(f"🚨 INCIDENT DETECTED")
            print(f"  Type: {r.get('incident_type', 'unknown').replace('_', ' ').title()}")
            print(f"  Severity: {r.get('severity_level', 'unknown').upper()} ({r.get('severity_score', 0)}/100)")
            print(f"  Confidence: {r.get('confidence', 0):.0%}")
            print(f"  Frames with Incident: {r.get('frames_with_incident', 0)}")
            print()
            
            if r.get("synopsis_title"):
                print(f"  Synopsis: {r.get('synopsis_title')}")
                print()
            
            if r.get("key_observations"):
                print(f"  Key Observations:")
                for obs in r.get("key_observations", []):
                    print(f"    • {obs}")
                print()
            
            if r.get("recommended_actions"):
                print(f"  Recommended Actions:")
                for action in r.get("recommended_actions", []):
                    print(f"    • {action}")
                print()
            
            # Determine fall type
            fall_type = "Unknown"
            severity = r.get('severity_score', 0)
            frames = r.get('frames_with_incident', 0)
            
            if r.get('incident_type') == 'fall':
                if severity >= 90 and frames >= 5:
                    fall_type = "Severe Fall - Person unable to get up, sustained incident"
                elif severity >= 70 and frames >= 3:
                    fall_type = "Moderate Fall - Person on ground, multiple frames"
                elif severity >= 70:
                    fall_type = "Sudden Fall - High severity, brief detection"
                else:
                    fall_type = "Minor Fall - Lower severity"
            
            print(f"  Fall Classification: {fall_type}")
            
        else:
            print(f"✅ NO INCIDENT DETECTED")
            print(f"  {r.get('description', 'Normal activity observed')}")
        
        print()
    
    # Performance analysis
    print(f"{'='*70}")
    print(f"⚡ PERFORMANCE ANALYSIS")
    print(f"{'='*70}")
    print()
    
    fastest = min(results, key=lambda x: x["processing_time"])
    slowest = max(results, key=lambda x: x["processing_time"])
    
    print(f"Fastest: {fastest['video_name']} - {fastest['processing_time']:.1f}s ({fastest.get('frames_analyzed', 0)} frames)")
    print(f"Slowest: {slowest['video_name']} - {slowest['processing_time']:.1f}s ({slowest.get('frames_analyzed', 0)} frames)")
    print(f"Average: {avg_processing_time:.1f}s")
    print()
    
    # Frames per second analysis
    print(f"Processing Speed:")
    for r in results:
        if r.get('frames_analyzed', 0) > 0:
            fps = r['frames_analyzed'] / r['processing_time']
            print(f"  {r['video_name']}: {fps:.2f} frames/second")
    
    print()
    print(f"{'='*70}")
    print("Analysis Complete!")
    print(f"{'='*70}")


if __name__ == "__main__":
    asyncio.run(main())
