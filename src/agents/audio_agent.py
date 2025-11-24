"""
Audio Agent for distress sound detection.
Analyzes audio from video feeds to detect distress sounds like screams, groans, calls for help.
Only activates if video has an audio track.
"""

from typing import Optional, Dict, Any, List
from pathlib import Path
import subprocess
import json

from src.agents.base_agent import BaseAgent
from src.models.incident import AudioAnalysis, DistressType


class AudioAgent(BaseAgent):
    """
    Agent responsible for audio distress detection.
    
    Detects distress sounds including:
    - Screams and cries for help
    - Groans and moans (pain indicators)
    - Loud thuds/crashes (fall sounds)
    - Prolonged silence (unusual inactivity)
    - Labored breathing
    """
    
    def __init__(self) -> None:
        """Initialize Audio Agent."""
        super().__init__(agent_name="AudioAgent")
        self.log_info("Audio Agent initialized")
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process audio analysis request.
        
        Args:
            input_data: Dictionary containing video_path and optional timestamp
        
        Returns:
            Dictionary with audio analysis results
        """
        video_path = input_data.get("video_path")
        timestamp = input_data.get("timestamp")
        
        if not video_path:
            return {"error": "No video_path provided"}
        
        analysis = await self.analyze_audio(video_path, timestamp)
        
        return {
            "audio_analysis": analysis,
            "has_audio": analysis.has_audio if analysis else False,
            "distress_detected": analysis.distress_detected if analysis else False
        }
    
    async def check_audio_available(self, video_path: str) -> bool:
        """
        Check if video has an audio track.
        
        Args:
            video_path: Path to video file
        
        Returns:
            True if audio track exists, False otherwise
        """
        try:
            # Use ffprobe to check for audio streams
            cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_streams',
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                self.log_warning(f"Could not probe video: {video_path}")
                return False
            
            data = json.loads(result.stdout)
            
            # Check if any stream is audio
            has_audio = any(
                stream.get('codec_type') == 'audio' 
                for stream in data.get('streams', [])
            )
            
            if has_audio:
                self.log_info(f"Audio track detected in video: {video_path}")
            else:
                self.log_info(f"No audio track in video: {video_path}")
            
            return has_audio
            
        except Exception as e:
            self.log_error(f"Error checking audio: {str(e)}")
            return False
    
    async def extract_audio(self, video_path: str, output_path: Optional[str] = None) -> Optional[str]:
        """
        Extract audio from video file.
        
        Args:
            video_path: Path to video file
            output_path: Optional output path for audio file
        
        Returns:
            Path to extracted audio file, or None if failed
        """
        try:
            if not output_path:
                video_file = Path(video_path)
                output_path = str(video_file.parent / f"{video_file.stem}_audio.wav")
            
            # Extract audio using ffmpeg
            cmd = [
                'ffmpeg',
                '-i', video_path,
                '-vn',  # No video
                '-acodec', 'pcm_s16le',  # PCM 16-bit
                '-ar', '16000',  # 16kHz sample rate
                '-ac', '1',  # Mono
                '-y',  # Overwrite
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                self.log_info(f"Audio extracted to: {output_path}")
                return output_path
            else:
                self.log_error(f"Failed to extract audio: {result.stderr}")
                return None
                
        except Exception as e:
            self.log_error(f"Error extracting audio: {str(e)}")
            return None
    
    async def analyze_audio(
        self,
        video_path: str,
        timestamp: Optional[float] = None
    ) -> Optional[AudioAnalysis]:
        """
        Analyze audio for distress sounds.
        
        Args:
            video_path: Path to video file
            timestamp: Optional timestamp to analyze (seconds)
        
        Returns:
            AudioAnalysis object if audio available, None otherwise
        """
        try:
            # Check if video has audio
            has_audio = await self.check_audio_available(video_path)
            
            if not has_audio:
                self.log_info("No audio track - skipping audio analysis")
                return None
            
            # Extract audio
            audio_path = await self.extract_audio(video_path)
            
            if not audio_path:
                self.log_warning("Could not extract audio - skipping analysis")
                return None
            
            # Analyze audio for distress sounds
            # In production, this would use ML models like:
            # - Audio classification (screams, groans, crashes)
            # - Speech recognition (calls for help)
            # - Anomaly detection (unusual sounds)
            
            # For now, return a simulated analysis
            analysis = await self._simulate_audio_analysis(audio_path, timestamp)
            
            self.log_info(f"Audio analysis complete: {analysis.distress_detected}")
            
            return analysis
            
        except Exception as e:
            self.log_error(f"Error analyzing audio: {str(e)}")
            return None
    
    async def _simulate_audio_analysis(
        self,
        audio_path: str,
        timestamp: Optional[float] = None
    ) -> AudioAnalysis:
        """
        Simulate audio analysis (placeholder for ML model).
        
        In production, this would use:
        - Audio classification models (YAMNet, VGGish)
        - Speech recognition (Whisper, Google Speech-to-Text)
        - Acoustic event detection
        
        Args:
            audio_path: Path to audio file
            timestamp: Optional timestamp
        
        Returns:
            AudioAnalysis object
        """
        # Placeholder: In production, analyze actual audio
        # For now, return no distress detected
        
        return AudioAnalysis(
            has_audio=True,
            distress_detected=False,
            distress_type=None,
            confidence=0.0,
            audio_features={
                "volume_level": "normal",
                "speech_detected": False,
                "unusual_sounds": False,
                "silence_duration": 0.0
            },
            timestamp=timestamp or 0.0
        )
    
    async def detect_distress_sounds(
        self,
        audio_path: str,
        timestamp: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Detect specific distress sounds in audio.
        
        Args:
            audio_path: Path to audio file
            timestamp: Optional timestamp
        
        Returns:
            Dictionary with detection results
        """
        # Placeholder for ML-based distress detection
        # In production, use models trained on:
        # - Scream detection
        # - Fall sound detection (thuds, crashes)
        # - Pain vocalization detection
        # - Help/emergency keyword detection
        
        detections = {
            "scream_detected": False,
            "fall_sound_detected": False,
            "help_keyword_detected": False,
            "pain_vocalization_detected": False,
            "unusual_silence": False,
            "confidence_scores": {
                "scream": 0.0,
                "fall": 0.0,
                "help": 0.0,
                "pain": 0.0
            }
        }
        
        return detections
    
    async def get_audio_features(self, audio_path: str) -> Dict[str, Any]:
        """
        Extract audio features for analysis.
        
        Args:
            audio_path: Path to audio file
        
        Returns:
            Dictionary of audio features
        """
        # Placeholder for audio feature extraction
        # In production, extract:
        # - MFCCs (Mel-frequency cepstral coefficients)
        # - Spectral features
        # - Zero-crossing rate
        # - Energy/volume levels
        # - Pitch/fundamental frequency
        
        features = {
            "duration": 0.0,
            "sample_rate": 16000,
            "channels": 1,
            "volume_mean": 0.0,
            "volume_std": 0.0,
            "spectral_centroid": 0.0,
            "zero_crossing_rate": 0.0
        }
        
        return features


# Distress sound patterns (for future ML training)
DISTRESS_PATTERNS = {
    "scream": {
        "description": "High-pitched, loud vocalization",
        "frequency_range": (2000, 4000),  # Hz
        "duration_range": (0.5, 3.0),  # seconds
        "volume_threshold": 0.7  # normalized
    },
    "groan": {
        "description": "Low-pitched pain vocalization",
        "frequency_range": (100, 500),  # Hz
        "duration_range": (1.0, 5.0),  # seconds
        "volume_threshold": 0.4
    },
    "thud": {
        "description": "Impact sound (fall)",
        "frequency_range": (50, 200),  # Hz
        "duration_range": (0.1, 0.5),  # seconds
        "volume_threshold": 0.6
    },
    "help_keywords": [
        "help",
        "emergency",
        "call 911",
        "call ambulance",
        "I fell",
        "I can't get up",
        "someone help"
    ]
}
