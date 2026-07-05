from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    twitch_client_id: str
    twitch_client_secret: str = ""
    twitch_bot_user_id: str
    twitch_broadcaster_user_id: str
    twitch_moderator_user_id: str
    twitch_access_token: str
    twitch_refresh_token: str = ""

    discord_webhook_url: str = ""
    database_path: Path = Path("data/hiradianbot.sqlite3")
    log_level: str = "INFO"
    intro_message: str = "👋 HiradianBot reporting for duty. 💜"
    auto_introduce: bool = True
    monitoring_enabled: bool = True
    discord_alerts_enabled: bool = True

    delete_score: int = Field(default=40, ge=1, le=1000)
    timeout_score: int = Field(default=60, ge=1, le=1000)
    ban_score: int = Field(default=85, ge=1, le=1000)
    attack_follow_count: int = Field(default=12, ge=2)
    attack_follow_window_seconds: int = Field(default=20, ge=1)
    attack_message_count: int = Field(default=10, ge=2)
    attack_message_window_seconds: int = Field(default=15, ge=1)
    timeout_seconds: int = Field(default=600, ge=1, le=1_209_600)
    offline_shield_mode: bool = False
