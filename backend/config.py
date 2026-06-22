from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # LLM Configuration (legacy — keys are now managed via the Models page in the DB)
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    llm_temperature: float = 0.3

    # SSH Configuration
    default_ssh_timeout: int = 30
    max_concurrent_ssh_connections: int = 5

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8001
    api_title: str = "SSH Troubleshooting AI Agent"
    api_version: str = "1.0.0"
    public_base_url: str = ""
    enable_api_docs: bool = False

    # Provider API keys (environment variable overrides for OpenAI-compatible providers)
    volcano_api_key: str = ""
    volcano_base_url: str = ""
    xiaomi_api_key: str = ""
    xiaomi_base_url: str = ""

    # CORS Configuration
    cors_origins: list = ["http://localhost:3000", "http://localhost:5173"]

    # Logging
    log_level: str = "INFO"
    log_retention_days: int = 30

    # Database. Defaults to local SQLite; set DATABASE_URL for Postgres/MySQL/etc.
    database_url: str = ""

    # MySQL (mec_monitor) — read-only connection for project/device data
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str = ""
    mysql_database: str = "mec_monitor"

    # Agent memory. "local" uses SQLite only; "honcho" uses Honcho with SQLite
    # fallback; "hybrid" writes to both and retrieves from both.
    memory_enabled: bool = True
    memory_provider: str = "local"
    memory_user_peer_id: str = "operator"
    memory_assistant_peer_id: str = "sshagent"
    memory_context_tokens: int = 2500
    memory_maintenance_interval_days: int = 7
    memory_summary_after_days: int = 30
    memory_max_local_records: int = 5000

    # Honcho configuration. HONCHO_API_KEY is required only when MEMORY_PROVIDER
    # is "honcho" or "hybrid".
    honcho_api_key: str = ""
    honcho_workspace_id: str = "infra-agent"
    honcho_environment: str = "production"
    honcho_base_url: str = ""

    # Security
    auth_enabled_by_default: bool = False
    enable_command_validation: bool = True
    strict_ssh_host_key_checking: bool = False
    dangerous_commands_blacklist: list = [
        "rm -rf",
        "dd if=/dev/zero",
        ":(){:|:&};:",
        "mkfs",
        "fdisk",
    ]

    # MEC device SSH configuration (for diagnose_mec module)
    ssh_key_path: str = ""
    ssh_cmd_path: str = "ssh"
    container_ssh_port: int = 10022
    container_ssh_user: str = "root"
    physical_ssh_users: str = "root,nvidia,lcfc,ema"
    physical_ssh_users_enabled: bool = False
    ssh_sudo_users: str = "lcfc,nvidia"
    ssh_ros_env_cmd: str = (
        "source /home/files/rvf/setup.bash 2>/dev/null || "
        "source /home/files/install/setup.bash 2>/dev/null || "
        "source /opt/ros/noetic/setup.bash 2>/dev/null"
    )
    event_image_fetch_mode: str = "ssh_exec"
    event_image_temp_dir: str = "/tmp/event_images"
    event_image_ttl_hours: int = 24

    # MongoDB radar data
    mongo_host: str = "172.172.5.6"
    mongo_port: int = 27017
    mongo_database: str = "radarData"

    # Event image HTTP base URL
    event_image_base_url: str = "http://172.172.5.6:7080"

    # RAG configuration
    rag_enabled: bool = True
    rag_chroma_dir: str = ""
    rag_embedding_model: str = "shibing624/text2vec-base-chinese"
    rag_chunk_size: int = 500
    rag_chunk_overlap: int = 50
    rag_top_k: int = 5

    # Feishu
    feishu_app_secret: str = ""

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"


# Load settings
settings = Settings()
