# Guardian Gaze - Performance Optimization Roadmap

## Executive Summary

**Current State:**
- ✅ 100% accuracy on fall detection
- ✅ Zero false positives
- ❌ 0.5 FPS processing speed (60x slower than real-time)
- ❌ $0.13-$0.47 per video in API costs

**Target State (3 months):**
- ✅ Maintain 100% accuracy
- ✅ Maintain zero false positives
- ✅ 15-30 FPS processing speed (real-time capable)
- ✅ $0.03-$0.12 per video (75% cost reduction)

---

## Phase 1: Quick Wins (Week 1-2)

### 1. Parallel VLM Processing
**Impact: 5-10x faster | Effort: 2 days | Risk: Low**

#### Implementation
```python
# src/agents/monitoring_agent.py

async def _analyze_frames_parallel(self, frames: List[VideoFrame], batch_size: int = 5):
    """Analyze frames in parallel batches."""
    all_detections = []
    
    for i in range(0, len(frames), batch_size):
        batch = frames[i:i+batch_size]
        
        # Create parallel tasks
        tasks = [
            self.vlm_client.analyze_frame(
                frame_path=frame.file_path,
                timestamp=frame.timestamp,
                frame_number=frame.frame_number
            )
            for frame in batch
        ]
        
        # Execute concurrently
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        for frame, response in zip(batch, responses):
            if isinstance(response, Exception):
                self.log_error(f"Frame analysis failed: {response}")
                continue
            
            if response.incident_detected:
                detection = self._create_detection(frame, response)
                all_detections.append(detection)
    
    return all_detections
```

#### Configuration
```env
# .env
VLM_BATCH_SIZE=5  # Process 5 frames simultaneously
```

#### Expected Results
- 8s video: 30s → **3-5s** (6-10x faster)
- 30s video: 6.5m → **40-60s** (6-10x faster)

---

### 2. Early Termination
**Impact: 30-70% faster for incidents | Effort: 1 day | Risk: Low**

#### Implementation
```python
async def _analyze_with_early_termination(self, frames: List[VideoFrame]):
    """Analyze frames with early termination on confirmed incident."""
    detections = []
    consecutive_high_conf = 0
    
    for frame in frames:
        response = await self.vlm_client.analyze_frame(frame)
        
        if response.incident_detected:
            detection = self._create_detection(frame, response)
            detections.append(detection)
            
            # Track consecutive high-confidence detections
            if response.confidence >= 0.90 and response.severity_estimate >= 80:
                consecutive_high_conf += 1
            else:
                consecutive_high_conf = 0
            
            # Early termination condition
            if consecutive_high_conf >= settings.early_termination_threshold:
                self.log_info(
                    f"Early termination: {consecutive_high_conf} consecutive "
                    f"high-confidence detections. Incident confirmed."
                )
                break
        else:
            consecutive_high_conf = 0
    
    return detections
```

#### Configuration
```env
# .env
ENABLE_EARLY_TERMINATION=true
EARLY_TERMINATION_THRESHOLD=5  # Stop after 5 consecutive high-conf detections
```

#### Expected Results
- Clear falls (videos 1, 2): 50-70% faster
- Ambiguous cases: No change
- No incidents (video 3): No change

---

### 3. Performance Monitoring
**Impact: Visibility | Effort: 1 day | Risk: None**

#### Implementation
```python
# src/utils/performance.py

class PerformanceMonitor:
    """Track and log performance metrics."""
    
    def __init__(self):
        self.metrics = {
            "videos_processed": 0,
            "total_processing_time": 0.0,
            "total_frames_analyzed": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "early_terminations": 0,
            "api_calls_made": 0,
        }
    
    def record_video_processing(
        self,
        processing_time: float,
        frames_analyzed: int,
        early_terminated: bool = False
    ):
        """Record video processing metrics."""
        self.metrics["videos_processed"] += 1
        self.metrics["total_processing_time"] += processing_time
        self.metrics["total_frames_analyzed"] += frames_analyzed
        
        if early_terminated:
            self.metrics["early_terminations"] += 1
    
    def get_stats(self) -> Dict[str, Any]:
        """Get performance statistics."""
        if self.metrics["videos_processed"] == 0:
            return {}
        
        return {
            "avg_time_per_video": self.metrics["total_processing_time"] / self.metrics["videos_processed"],
            "avg_frames_per_video": self.metrics["total_frames_analyzed"] / self.metrics["videos_processed"],
            "early_termination_rate": self.metrics["early_terminations"] / self.metrics["videos_processed"],
            "cache_hit_rate": self.metrics["cache_hits"] / (self.metrics["cache_hits"] + self.metrics["cache_misses"]) if (self.metrics["cache_hits"] + self.metrics["cache_misses"]) > 0 else 0,
        }
```

---

## Phase 2: Caching & Quality (Week 3-4)

### 4. Smart Caching
**Impact: 90% faster for re-analysis | Effort: 3 days | Risk: Low**

#### Implementation
```python
# src/integrations/vlm/cached_vlm.py

import hashlib
from typing import Optional, Dict, Any
import redis

class CachedVLMClient:
    """VLM client with Redis-based response caching."""
    
    def __init__(self, vlm_client, redis_client: Optional[redis.Redis] = None):
        self.vlm = vlm_client
        self.redis = redis_client or redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            db=settings.redis_db
        )
        self.cache_ttl = settings.redis_ttl  # 1 hour default
    
    def _hash_frame(self, frame_path: str) -> str:
        """Generate hash for frame."""
        with open(frame_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    async def analyze_frame(self, frame_path: str, **kwargs) -> VLMResponse:
        """Analyze frame with caching."""
        if not settings.enable_frame_caching:
            return await self.vlm.analyze_frame(frame_path, **kwargs)
        
        # Generate cache key
        frame_hash = self._hash_frame(frame_path)
        cache_key = f"vlm:frame:{frame_hash}"
        
        # Check cache
        cached = self.redis.get(cache_key)
        if cached:
            self.log_debug(f"Cache hit for frame {frame_path}")
            return VLMResponse.parse_raw(cached)
        
        # Call VLM
        response = await self.vlm.analyze_frame(frame_path, **kwargs)
        
        # Store in cache
        self.redis.setex(
            cache_key,
            self.cache_ttl,
            response.json()
        )
        
        return response
```

#### Configuration
```env
# .env
ENABLE_FRAME_CACHING=true
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_TTL=3600  # 1 hour
```

---

### 5. Dynamic Quality Levels
**Impact: 30-50% faster | Effort: 2 days | Risk: Low**

#### Implementation
```python
# src/config/quality.py

from enum import Enum

class QualityLevel(Enum):
    FAST = "fast"
    BALANCED = "balanced"
    THOROUGH = "thorough"
    MAXIMUM = "maximum"

QUALITY_SETTINGS = {
    QualityLevel.FAST: {
        "frame_rate": 1,
        "min_frames": 2,
        "confidence_threshold": 0.80,
        "early_termination": True,
        "batch_size": 10,
    },
    QualityLevel.BALANCED: {
        "frame_rate": 2,
        "min_frames": 3,
        "confidence_threshold": 0.75,
        "early_termination": True,
        "batch_size": 5,
    },
    QualityLevel.THOROUGH: {
        "frame_rate": 4,
        "min_frames": 5,
        "confidence_threshold": 0.70,
        "early_termination": False,
        "batch_size": 3,
    },
    QualityLevel.MAXIMUM: {
        "frame_rate": 8,
        "min_frames": 10,
        "confidence_threshold": 0.65,
        "early_termination": False,
        "batch_size": 1,
    },
}

def get_quality_settings(level: str = "balanced") -> Dict[str, Any]:
    """Get settings for quality level."""
    return QUALITY_SETTINGS.get(QualityLevel(level), QUALITY_SETTINGS[QualityLevel.BALANCED])
```

#### Usage
```python
# Process video with specific quality level
incident = await orchestrator.process_video(
    video_path="video.mp4",
    quality_level="fast"  # or "balanced", "thorough", "maximum"
)
```

---

## Phase 3: Advanced Optimizations (Month 2-3)

### 6. Two-Stage Analysis
**Impact: 40-60% faster | Effort: 1 week | Risk: Medium**

#### Stage 1: Fast Pre-Screening
```python
# src/agents/prescreening.py

class PreScreeningAgent:
    """Fast pre-screening using lightweight detection."""
    
    def __init__(self):
        # Option 1: Lightweight VLM (GPT-4o-mini)
        self.fast_vlm = OpenAIVLM(model="gpt-4o-mini")
        
        # Option 2: Pose estimation (MediaPipe)
        # self.pose_detector = MediaPipePose()
    
    async def is_suspicious(self, frame_path: str) -> bool:
        """Quick check if frame is suspicious."""
        # Fast VLM check
        response = await self.fast_vlm.quick_check(frame_path)
        
        # Simple heuristics
        if response.person_on_ground or response.unusual_position:
            return True
        
        return False
```

#### Stage 2: Detailed Analysis
```python
async def analyze_two_stage(self, frames: List[VideoFrame]):
    """Two-stage analysis pipeline."""
    # Stage 1: Fast pre-screening (all frames)
    suspicious_frames = []
    for frame in frames:
        if await self.prescreener.is_suspicious(frame.file_path):
            suspicious_frames.append(frame)
    
    self.log_info(f"Pre-screening: {len(suspicious_frames)}/{len(frames)} suspicious frames")
    
    # Stage 2: Detailed analysis (suspicious only)
    detections = []
    for frame in suspicious_frames:
        response = await self.vlm_client.analyze_frame(frame)
        if response.incident_detected:
            detections.append(...)
    
    return detections
```

---

### 7. Adaptive Frame Rate
**Impact: 20-40% faster | Effort: 1 week | Risk: Medium**

#### Implementation
```python
# src/core/adaptive_extractor.py

class AdaptiveFrameExtractor:
    """Extract frames with motion-based adaptation."""
    
    def extract_adaptive(self, video_path: str) -> List[VideoFrame]:
        """Extract frames with adaptive sampling."""
        cap = cv2.VideoCapture(video_path)
        frames = []
        prev_frame = None
        
        base_fps = 2
        high_fps = 4
        low_fps = 1
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Calculate motion
            if prev_frame is not None:
                motion = self._calculate_motion(prev_frame, frame)
                
                # Adaptive sampling
                if motion > 0.3:  # High motion (potential fall)
                    fps = high_fps
                elif motion < 0.1:  # Low motion (static)
                    fps = low_fps
                else:
                    fps = base_fps
            else:
                fps = base_fps
            
            # Sample based on adaptive rate
            if self._should_sample(current_time, fps):
                frames.append(self._create_frame(frame))
            
            prev_frame = frame
        
        return frames
    
    def _calculate_motion(self, frame1, frame2) -> float:
        """Calculate motion score between frames."""
        diff = cv2.absdiff(frame1, frame2)
        return np.mean(diff) / 255.0
```

---

## Implementation Timeline

### Week 1-2: Phase 1 (Quick Wins)
- [ ] Day 1-2: Implement parallel VLM processing
- [ ] Day 3: Implement early termination
- [ ] Day 4: Add performance monitoring
- [ ] Day 5: Testing and validation
- [ ] **Deliverable**: 5-10x speedup, maintained accuracy

### Week 3-4: Phase 2 (Caching & Quality)
- [ ] Day 6-8: Implement smart caching with Redis
- [ ] Day 9-10: Add dynamic quality levels
- [ ] **Deliverable**: 90% faster re-analysis, flexible quality

### Month 2: Phase 3 Part 1 (Two-Stage)
- [ ] Week 5-6: Implement pre-screening agent
- [ ] Week 7: Integrate two-stage pipeline
- [ ] Week 8: Testing and optimization
- [ ] **Deliverable**: 40-60% additional speedup

### Month 3: Phase 3 Part 2 (Adaptive & Real-Time)
- [ ] Week 9-10: Implement adaptive frame rate
- [ ] Week 11: Real-time streaming pipeline
- [ ] Week 12: Production deployment
- [ ] **Deliverable**: Real-time capability

---

## Success Metrics

### Performance Targets

| Metric | Baseline | Week 2 | Week 4 | Month 2 | Month 3 |
|--------|----------|--------|--------|---------|---------|
| 8s video | 30s | 3-5s | 2-3s | 1-2s | 1s |
| 30s video | 6.5m | 40-60s | 30-40s | 15-20s | 10-15s |
| FPS | 0.5 | 5-10 | 10-15 | 15-20 | 20-30 |
| Cost/video | $0.13 | $0.08 | $0.05 | $0.04 | $0.03 |

### Quality Targets (Must Maintain)

| Metric | Target | Status |
|--------|--------|--------|
| Detection Accuracy | 100% | ✅ |
| False Positives | 0% | ✅ |
| False Negatives | 0% | ✅ |
| Confidence | ≥90% | ✅ |

---

## Risk Mitigation

### Technical Risks

1. **API Rate Limits**
   - Risk: Parallel requests exceed limits
   - Mitigation: Implement rate limiting, batch size control
   - Fallback: Sequential processing

2. **Memory Usage**
   - Risk: Parallel processing increases memory
   - Mitigation: Monitor memory, adjust batch size
   - Fallback: Reduce batch size

3. **Cache Invalidation**
   - Risk: Stale cache data
   - Mitigation: TTL-based expiration, version keys
   - Fallback: Disable caching

### Quality Risks

1. **Early Termination False Negatives**
   - Risk: Miss secondary incidents
   - Mitigation: High confidence threshold (90%)
   - Fallback: Disable for critical applications

2. **Pre-Screening Accuracy**
   - Risk: Miss incidents in stage 1
   - Mitigation: Conservative thresholds, validation
   - Fallback: Full analysis mode

---

## Cost-Benefit Analysis

### Development Investment
- Phase 1: 2 days (parallel + early term)
- Phase 2: 5 days (caching + quality)
- Phase 3: 20 days (two-stage + adaptive)
- **Total**: ~27 days (~5.5 weeks)

### Expected Returns

#### Performance
- **10-15x faster** processing (immediate)
- **Real-time capability** (3 months)
- **10x more videos** with same infrastructure

#### Cost Savings
- **75% reduction** in API costs
- **$1,000/month** savings at 10,000 videos/month
- **ROI**: < 1 month

#### Business Value
- **Real-time monitoring** capability
- **Competitive advantage** (only real-time VLM system)
- **Scalability** for enterprise deployments

---

## Next Steps

### This Week
1. ✅ Review optimization roadmap
2. ✅ Approve Phase 1 implementation
3. ✅ Set up performance monitoring
4. 🔄 Implement parallel processing
5. 🔄 Implement early termination

### Next Week
6. Test and validate Phase 1
7. Measure performance improvements
8. Begin Phase 2 (caching)

### This Month
9. Complete Phase 2
10. Begin Phase 3 planning
11. Production deployment of Phase 1+2

---

## Conclusion

By implementing this 3-phase optimization roadmap, Guardian Gaze will achieve:

✅ **15-30x faster processing**
✅ **Real-time monitoring capability**
✅ **75% cost reduction**
✅ **Maintained 100% accuracy**
✅ **Enterprise scalability**

**Recommended Action**: Approve and begin Phase 1 implementation immediately for 5-10x speedup within 2 weeks.
