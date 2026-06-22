"""Compatibility layer for mec_agent tools migrated to infra-agent.

Provides get_current_model_config() and other helpers that the copied
tool modules expect from mec_agent's agent.py.
"""
import logging
from db import SessionLocal
from models_db import ModelConfig
from crypto import decrypt_secret_deep

logger = logging.getLogger(__name__)


def get_current_model_config() -> dict:
    """Get the currently active model configuration from the DB.

    Returns {model, api_key, base_url} matching the schema expected by
    mec_agent tools (tool_mongodb, tool_evolve, tool_project, tool_device).
    """
    db = SessionLocal()
    try:
        enabled = db.query(ModelConfig).filter(ModelConfig.enabled == True).first()
        if enabled and enabled.api_key:
            raw_key = decrypt_secret_deep(enabled.api_key)
            if raw_key:
                from models_registry import PROVIDERS, _OPENAI_COMPAT_BASE_URLS
                pid = enabled.provider
                base_url = _OPENAI_COMPAT_BASE_URLS.get(pid, "")
                model = enabled.model_name or (PROVIDERS.get(pid, {}).get("models", [None])[0] if PROVIDERS.get(pid, {}).get("models") else "")
                return {
                    "model": model,
                    "api_key": raw_key,
                    "base_url": base_url,
                }

        # Fallback: try volcano env vars
        from config import settings
        if settings.volcano_api_key:
            return {
                "model": "deepseek-v4-flash",
                "api_key": settings.volcano_api_key,
                "base_url": settings.volcano_base_url or "https://ark.cn-beijing.volces.com/api/coding/v3",
            }
        if settings.xiaomi_api_key:
            return {
                "model": "mimo-v2.5-pro",
                "api_key": settings.xiaomi_api_key,
                "base_url": settings.xiaomi_base_url or "https://api.xiaomimimo.com/v1",
            }
    except Exception as e:
        logger.warning("get_current_model_config failed: %s", e)
    finally:
        db.close()

    return {"model": "", "api_key": "", "base_url": ""}
