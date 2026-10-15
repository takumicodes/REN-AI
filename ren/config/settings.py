"""
REN Configuration and Settings Module
Provides centralized, strongly typed configuration with environment overrides and Pathlib support.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional


@dataclass
class PathSettings:
    """Workspace and data directory paths."""
    ROOT_DIR: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent.parent)
    DATA_DIR: Path = field(init=False)
    LOGS_DIR: Path = field(init=False)
    SKILLS_DIR: Path = field(init=False)
    ACTIVE_SKILLS_DIR: Path = field(init=False)
    QUARANTINE_SKILLS_DIR: Path = field(init=False)
    BACKUP_SKILLS_DIR: Path = field(init=False)
    SESSIONS_DIR: Path = field(init=False)
    BOOKS_DIR: Path = field(init=False)
    CHATS_DIR: Path = field(init=False)
    DB_PATH: Path = field(init=False)
    LEGACY_MEMORY_FILE: Path = field(init=False)
    ERROR_LOG_FILE: Path = field(init=False)
    DREAM_LOG_FILE: Path = field(init=False)

    def __post_init__(self):
        data_env = os.getenv("REN_DATA_DIR")
        self.DATA_DIR = Path(data_env).resolve() if data_env else (self.ROOT_DIR / "data")
        self.LOGS_DIR = self.ROOT_DIR / "logs"
        self.SKILLS_DIR = self.ROOT_DIR / "skills"
        self.ACTIVE_SKILLS_DIR = self.SKILLS_DIR / "active"
        self.QUARANTINE_SKILLS_DIR = self.SKILLS_DIR / "quarantine"
        self.BACKUP_SKILLS_DIR = self.SKILLS_DIR / "backups"
        self.SESSIONS_DIR = self.DATA_DIR / "sessions"
        self.BOOKS_DIR = self.ROOT_DIR / "books"
        self.CHATS_DIR = self.ROOT_DIR / "chats"
        self.DB_PATH = self.DATA_DIR / "ren_memory.db"
        self.LEGACY_MEMORY_FILE = self.ROOT_DIR / "memory.json"
        self.ERROR_LOG_FILE = self.ROOT_DIR / "error_log.json"
        self.DREAM_LOG_FILE = self.ROOT_DIR / "dream_history.log"

        # Ensure essential directories exist
        for d in [
            self.DATA_DIR,
            self.LOGS_DIR,
            self.SKILLS_DIR,
            self.ACTIVE_SKILLS_DIR,
            self.QUARANTINE_SKILLS_DIR,
            self.BACKUP_SKILLS_DIR,
            self.SESSIONS_DIR,
            self.BOOKS_DIR,
            self.CHATS_DIR,
        ]:
            d.mkdir(parents=True, exist_ok=True)


@dataclass
class ModelSettings:
    """Model provider configuration."""
    PROVIDER: str = os.getenv("REN_MODEL_PROVIDER", "ollama")
    OLLAMA_HOST: str = os.getenv("REN_OLLAMA_HOST", "http://localhost:11434")
    OLLAMA_GENERATE_ENDPOINT: str = os.getenv("REN_OLLAMA_ENDPOINT", "http://localhost:11434/api/generate")
    MODEL_NAME: str = os.getenv("REN_MODEL_NAME", "gemma4:31b-cloud")
    DEFAULT_TEMPERATURE: float = float(os.getenv("REN_TEMPERATURE", "0.3"))
    MAX_TOKENS_SIMPLE: int = int(os.getenv("REN_MAX_TOKENS_SIMPLE", "1024"))
    MAX_TOKENS_AGENT: int = int(os.getenv("REN_MAX_TOKENS_AGENT", "4096"))
    MAX_TOKENS_PLANNING: int = int(os.getenv("REN_MAX_TOKENS_PLANNING", "1024"))
    NUM_CTX: int = int(os.getenv("REN_NUM_CTX", "16384"))
    TIMEOUT_SECONDS: int = int(os.getenv("REN_LLM_TIMEOUT", "120"))
    # Cloud Hosted Model settings
    GEMINI_API_KEY: Optional[str] = field(default_factory=lambda: os.getenv("GEMINI_API_KEY") or os.getenv("REN_GEMINI_API_KEY"))
    OPENAI_API_KEY: Optional[str] = field(default_factory=lambda: os.getenv("OPENAI_API_KEY") or os.getenv("REN_OPENAI_API_KEY"))
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    CLOUD_MODEL_NAME: str = os.getenv("REN_CLOUD_MODEL_NAME", "")



@dataclass
class AgentSettings:
    """Autonomous agent loop and context settings."""
    MAX_LOOP_ITERATIONS: int = int(os.getenv("REN_MAX_LOOP_STEPS", "15"))
    STEP_TIMEOUT_SECONDS: int = int(os.getenv("REN_STEP_TIMEOUT", "60"))
    MAX_REPEATED_FAILURES: int = 2
    LOOP_DETECTION_WINDOW: int = 3
    CONTEXT_BUDGET_TOKENS: int = int(os.getenv("REN_CONTEXT_BUDGET", "16384"))
    MEMORY_BUDGET_TOKENS: int = int(os.getenv("REN_MEMORY_BUDGET", "2000"))
    SKILLS_BUDGET_TOKENS: int = int(os.getenv("REN_SKILLS_BUDGET", "2000"))
    HISTORY_BUDGET_TOKENS: int = int(os.getenv("REN_HISTORY_BUDGET", "4000"))
    ENABLE_SELF_HEALING: bool = True
    ENABLE_DRY_RUN: bool = False


@dataclass
class SecuritySettings:
    """Permission and sandboxing security levels."""
    AUTO_APPROVE_SAFE: bool = True
    REQUIRE_CONFIRMATION_FOR_MODIFICATIONS: bool = True
    ALLOW_SHELL_COMMANDS: bool = True
    ALLOW_ARBITRARY_PYTHON: bool = True  # Prefer structured tools & validated skills
    RESTRICT_TO_WORKSPACE: bool = False
    BLOCKED_COMMANDS: List[str] = field(default_factory=lambda: [
        "rmdir /s /q c:\\",
        "rmdir /s /q c:\\windows",
        "format",
        "del /f /s /q c:\\windows",
        ":(){ :|:& };:",
        "mkfs",
        "dd if=/dev/zero",
        "aircrack-ng",
        "airodump-ng",
        "airmon-ng",
        "wifite",
        "reaver",
        "pixiewps",
        "hydra",
        "hashcat",
        "john --",
        "sqlmap",
        "msfconsole",
        "msfvenom",
        "mimikatz",
        "arpspoof",
        "bettercap",
        "ettercap",
        "responder.py",
        "evil-winrm",
        "slowloris",
        "hping3",
        "masscan",
    ])


@dataclass
class AutonomySettings:
    """Autonomous initiative engine settings."""
    ENABLED: bool = os.getenv("REN_AUTONOMY_ENABLED", "true").lower() in ("true", "1", "yes")
    COOLDOWN_SECONDS: int = int(os.getenv("REN_AUTONOMY_COOLDOWN", "300"))
    MIN_CURIOSITY_THRESHOLD: float = float(os.getenv("REN_AUTONOMY_CURIOSITY_THRESHOLD", "0.6"))
    MIN_IMPORTANCE_THRESHOLD: float = float(os.getenv("REN_AUTONOMY_IMPORTANCE_THRESHOLD", "0.7"))
    MAX_MESSAGES_PER_HOUR: int = int(os.getenv("REN_AUTONOMY_MAX_PER_HOUR", "3"))
    QUIET_HOURS_ENABLED: bool = False
    QUIET_HOURS_START: int = 23
    QUIET_HOURS_END: int = 7


@dataclass
class DeveloperSettings:
    """Developer/Admin mode security and capability settings."""
    SECRET_KEY: Optional[str] = None
    DEFAULT_DEBUG: bool = False
    ENABLE_SKILL_DEV: bool = True
    ENABLE_ADVANCED_TOOLS: bool = True
    ENABLE_AUTONOMOUS_TOOLS: bool = True

    def __post_init__(self):
        explicit_secret = os.getenv("REN_DEVELOPER_SECRET", "").strip()
        is_cloud = bool(
            os.getenv("RENDER")
            or os.getenv("REN_CLOUD_MODE", "").lower() in ("true", "1", "yes")
            or os.getenv("ENVIRONMENT") == "production"
            or os.getenv("REN_ENVIRONMENT") == "production"
        )
        if explicit_secret:
            self.SECRET_KEY = explicit_secret
        elif not is_cloud:
            # Only provide default development passkey when running locally on desktop
            self.SECRET_KEY = "ren_dev_admin_2026"
        else:
            self.SECRET_KEY = None


@dataclass
class SystemSettings:
    """Overall system settings and persona."""
    ASSISTANT_NAME: str = "Ren"
    CREATOR_NAME: str = "Sadiq"
    CREATOR_NICKNAME: str = "Cyan Code"
    VERSION: str = "2.0.0"
    LOG_LEVEL: str = os.getenv("REN_LOG_LEVEL", "INFO")
    IS_CLOUD: bool = field(
        default_factory=lambda: bool(
            os.getenv("RENDER")
            or os.getenv("REN_CLOUD_MODE", "").lower() in ("true", "1", "yes")
            or os.getenv("ENVIRONMENT") == "production"
            or os.getenv("REN_ENVIRONMENT") == "production"
        )
    )
    PATHS: PathSettings = field(default_factory=PathSettings)
    MODEL: ModelSettings = field(default_factory=ModelSettings)
    AGENT: AgentSettings = field(default_factory=AgentSettings)
    SECURITY: SecuritySettings = field(default_factory=SecuritySettings)
    AUTONOMY: AutonomySettings = field(default_factory=AutonomySettings)
    DEVELOPER: DeveloperSettings = field(default_factory=DeveloperSettings)



# Global singleton settings instance
settings = SystemSettings()
