"""
Configuration management for Guardian Gaze system.
Handles environment variables and application settings.
"""

from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Application Settings
    app_name: str = Field(default="Guardian Gaze", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=True, alias="DEBUG")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # AI/ML API Keys
    anthropic_api_key: Optional[str] = Field(default=None, alias="ANTHROPIC_API_KEY")
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    langchain_api_key: Optional[str] = Field(default=None, alias="LANGCHAIN_API_KEY")
    langchain_tracing_v2: bool = Field(default=False, alias="LANGCHAIN_TRACING_V2")
    langchain_project: str = Field(default="guardian-gaze", alias="LANGCHAIN_PROJECT")

    # Communication APIs
    twilio_account_sid: Optional[str] = Field(default=None, alias="TWILIO_ACCOUNT_SID")
    twilio_auth_token: Optional[str] = Field(default=None, alias="TWILIO_AUTH_TOKEN")
    twilio_phone_number: Optional[str] = Field(default=None, alias="TWILIO_PHONE_NUMBER")
    twilio_whatsapp_number: Optional[str] = Field(default=None, alias="TWILIO_WHATSAPP_NUMBER")
    
    sendgrid_api_key: Optional[str] = Field(default=None, alias="SENDGRID_API_KEY")
    sendgrid_from_email: str = Field(default="alerts@guardiangaze.ai", alias="SENDGRID_FROM_EMAIL")
    sendgrid_from_name: str = Field(default="Guardian Gaze Alerts", alias="SENDGRID_FROM_NAME")

    # Database Configuration
    database_url: str = Field(
        default="postgresql://guardian_user:guardian_pass@localhost:5432/guardian_gaze",
        alias="DATABASE_URL"
    )
    db_host: str = Field(default="localhost", alias="DB_HOST")
    db_port: int = Field(default=5432, alias="DB_PORT")
    db_name: str = Field(default="guardian_gaze", alias="DB_NAME")
    db_user: str = Field(default="guardian_user", alias="DB_USER")
    db_password: str = Field(default="guardian_pass", alias="DB_PASSWORD")
    db_pool_size: int = Field(default=10, alias="DB_POOL_SIZE")
    db_max_overflow: int = Field(default=20, alias="DB_MAX_OVERFLOW")

    # Redis Configuration
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    redis_host: str = Field(default="localhost", alias="REDIS_HOST")
    redis_port: int = Field(default=6379, alias="REDIS_PORT")
    redis_db: int = Field(default=0, alias="REDIS_DB")
    redis_password: Optional[str] = Field(default=None, alias="REDIS_PASSWORD")
    redis_ttl: int = Field(default=3600, alias="REDIS_TTL")

    # Video Processing Settings
    video_frame_rate: float = Field(default=1.0, alias="VIDEO_FRAME_RATE")
    video_max_duration: int = Field(default=20, alias="VIDEO_MAX_DURATION")
    video_storage_path: str = Field(default="./data/videos", alias="VIDEO_STORAGE_PATH")
    frame_storage_path: str = Field(default="./data/frames", alias="FRAME_STORAGE_PATH")
    frame_retention_hours: int = Field(default=24, alias="FRAME_RETENTION_HOURS")

    # Incident Detection Settings
    incident_severity_threshold_minor: int = Field(default=40, alias="INCIDENT_SEVERITY_THRESHOLD_MINOR")
    incident_severity_threshold_moderate: int = Field(default=70, alias="INCIDENT_SEVERITY_THRESHOLD_MODERATE")
    incident_confidence_threshold: float = Field(default=0.75, alias="INCIDENT_CONFIDENCE_THRESHOLD")
    incident_multi_frame_validation: int = Field(default=2, alias="INCIDENT_MULTI_FRAME_VALIDATION")
    
    # Performance Optimization Settings
    vlm_batch_size: int = Field(default=5, alias="VLM_BATCH_SIZE")
    enable_early_termination: bool = Field(default=True, alias="ENABLE_EARLY_TERMINATION")
    early_termination_threshold: int = Field(default=5, alias="EARLY_TERMINATION_THRESHOLD")
    enable_performance_monitoring: bool = Field(default=True, alias="ENABLE_PERFORMANCE_MONITORING")

    # VLM Configuration - Two-Stage Analysis
    vlm_provider: str = Field(default="anthropic", alias="VLM_PROVIDER")
    
    # Stage 1: Pre-screening
    vlm_prescreening_model: str = Field(default="claude-3-5-haiku-20241022", alias="VLM_PRESCREENING_MODEL")
    vlm_prescreening_max_tokens: int = Field(default=512, alias="VLM_PRESCREENING_MAX_TOKENS")
    vlm_prescreening_temperature: float = Field(default=0.3, alias="VLM_PRESCREENING_TEMPERATURE")
    
    # Stage 2: Detailed Analysis
    vlm_detailed_model: str = Field(default="claude-3-5-sonnet-20241022", alias="VLM_DETAILED_MODEL")
    vlm_detailed_max_tokens: int = Field(default=1024, alias="VLM_DETAILED_MAX_TOKENS")
    vlm_detailed_temperature: float = Field(default=0.3, alias="VLM_DETAILED_TEMPERATURE")
    
    # Two-Stage Settings
    enable_two_stage_analysis: bool = Field(default=True, alias="ENABLE_TWO_STAGE_ANALYSIS")
    prescreening_confidence_threshold: float = Field(default=0.50, alias="PRESCREENING_CONFIDENCE_THRESHOLD")
    detailed_analysis_threshold: float = Field(default=0.75, alias="DETAILED_ANALYSIS_THRESHOLD")
    
    # General VLM Settings
    vlm_max_retries: int = Field(default=3, alias="VLM_MAX_RETRIES")

    # Agent Configuration
    agent_timeout: int = Field(default=30, alias="AGENT_TIMEOUT")
    agent_max_iterations: int = Field(default=5, alias="AGENT_MAX_ITERATIONS")
    enable_reasoning_trace: bool = Field(default=True, alias="ENABLE_REASONING_TRACE")

    # Reporting Configuration
    reporting_channels: str = Field(default="email,whatsapp,sms", alias="REPORTING_CHANNELS")
    reporting_retry_attempts: int = Field(default=3, alias="REPORTING_RETRY_ATTEMPTS")
    reporting_retry_delay: int = Field(default=5, alias="REPORTING_RETRY_DELAY")

    # Contact Management
    primary_contact_email: Optional[str] = Field(default=None, alias="PRIMARY_CONTACT_EMAIL")
    primary_contact_phone: Optional[str] = Field(default=None, alias="PRIMARY_CONTACT_PHONE")
    secondary_contact_email: Optional[str] = Field(default=None, alias="SECONDARY_CONTACT_EMAIL")
    secondary_contact_phone: Optional[str] = Field(default=None, alias="SECONDARY_CONTACT_PHONE")

    # Audio Processing
    enable_audio_processing: bool = Field(default=False, alias="ENABLE_AUDIO_PROCESSING")
    audio_sample_rate: int = Field(default=16000, alias="AUDIO_SAMPLE_RATE")
    whisper_model: str = Field(default="base", alias="WHISPER_MODEL")

    # Voice Call Settings
    enable_voice_calls: bool = Field(default=False, alias="ENABLE_VOICE_CALLS")
    voice_call_language: str = Field(default="en-US", alias="VOICE_CALL_LANGUAGE")
    voice_call_voice: str = Field(default="alice", alias="VOICE_CALL_VOICE")

    # Observability
    enable_prometheus: bool = Field(default=True, alias="ENABLE_PROMETHEUS")
    prometheus_port: int = Field(default=9090, alias="PROMETHEUS_PORT")
    enable_sentry: bool = Field(default=False, alias="ENABLE_SENTRY")
    sentry_dsn: Optional[str] = Field(default=None, alias="SENTRY_DSN")
    sentry_traces_sample_rate: float = Field(default=0.1, alias="SENTRY_TRACES_SAMPLE_RATE")

    # Dashboard Settings
    dashboard_port: int = Field(default=8501, alias="DASHBOARD_PORT")
    dashboard_host: str = Field(default="0.0.0.0", alias="DASHBOARD_HOST")

    # API Server Settings
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    api_workers: int = Field(default=4, alias="API_WORKERS")
    api_reload: bool = Field(default=True, alias="API_RELOAD")

    # Security
    secret_key: str = Field(default="change_me_in_production", alias="SECRET_KEY")
    jwt_secret_key: str = Field(default="change_me_in_production", alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expiration_minutes: int = Field(default=60, alias="JWT_EXPIRATION_MINUTES")

    # File Upload Settings
    max_upload_size_mb: int = Field(default=100, alias="MAX_UPLOAD_SIZE_MB")
    allowed_video_formats: str = Field(default="mp4,avi,mov,mkv,webm", alias="ALLOWED_VIDEO_FORMATS")

    # Performance Settings
    max_concurrent_videos: int = Field(default=5, alias="MAX_CONCURRENT_VIDEOS")
    worker_threads: int = Field(default=4, alias="WORKER_THREADS")
    enable_gpu: bool = Field(default=False, alias="ENABLE_GPU")
    gpu_device_id: int = Field(default=0, alias="GPU_DEVICE_ID")

    # Testing
    test_video_path: str = Field(default="./tests/fixtures/videos", alias="TEST_VIDEO_PATH")
    test_mode: bool = Field(default=False, alias="TEST_MODE")

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level."""
        allowed = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in allowed:
            raise ValueError(f"Log level must be one of {allowed}")
        return v.upper()

    @field_validator("vlm_provider")
    @classmethod
    def validate_vlm_provider(cls, v: str) -> str:
        """Validate VLM provider."""
        allowed = ["anthropic", "openai"]
        if v.lower() not in allowed:
            raise ValueError(f"VLM provider must be one of {allowed}")
        return v.lower()

    @property
    def reporting_channels_list(self) -> List[str]:
        """Get reporting channels as a list."""
        return [ch.strip() for ch in self.reporting_channels.split(",")]

    @property
    def allowed_video_formats_list(self) -> List[str]:
        """Get allowed video formats as a list."""
        return [fmt.strip() for fmt in self.allowed_video_formats.split(",")]

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.app_env.lower() == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development."""
        return self.app_env.lower() == "development"


# Global settings instance
settings = Settings()
