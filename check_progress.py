"""
Quick script to check if test_all_videos.py has completed.
"""

import os
import time

# Check if there's a results file or completion marker
results_file = "video_analysis_results.txt"

if os.path.exists(results_file):
    print("✅ Analysis complete! Results saved to:", results_file)
    with open(results_file, 'r') as f:
        print(f.read())
else:
    print("🔄 Analysis still running...")
    print("Expected completion: ~15-20 minutes from start")
    print()
    print("Current time:", time.strftime("%H:%M:%S"))
    print()
    print("This demonstrates why we need the optimizations:")
    print("• Current: 15-20 minutes for 6 videos")
    print("• With Phase 1 optimizations: 2-3 minutes (5-10x faster)")
    print("• With all optimizations: < 1 minute (15-30x faster)")
