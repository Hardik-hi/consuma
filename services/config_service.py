"""Configuration service for loading and managing app configuration."""
import json
import os
from pathlib import Path
from typing import List
from urllib.parse import urlparse


class ConfigService:
    """Service for loading and managing application configuration."""

    _whitelist_cache: List[str] = None
    _config_path: Path = None

    @classmethod
    def _get_config_path(cls) -> Path:
        """Get the path to the config directory."""
        if cls._config_path is None:
            # Get the project root (parent of services directory)
            project_root = Path(__file__).parent.parent
            cls._config_path = project_root / "config" / "whitelist.json"
        return cls._config_path

    @classmethod
    def load_whitelist(cls) -> List[str]:
        """
        Load allowed callback URLs from the whitelist configuration file.
        
        Returns:
            List of allowed callback URL patterns/domains
        """
        if cls._whitelist_cache is not None:
            return cls._whitelist_cache

        config_path = cls._get_config_path()
        
        if not config_path.exists():
            raise FileNotFoundError(
                f"Whitelist configuration file not found at {config_path}"
            )

        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)
                cls._whitelist_cache = config.get("allowed_callback_urls", [])
                return cls._whitelist_cache
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in whitelist config: {e}")
        except Exception as e:
            raise RuntimeError(f"Error loading whitelist config: {e}")

    @classmethod
    def is_url_whitelisted(cls, url: str) -> bool:
        """
        Check if a callback URL is in the whitelist.
        
        Supports both exact URL matching and domain-based matching.
        
        Args:
            url: The callback URL to validate
            
        Returns:
            True if URL is whitelisted, False otherwise
        """
        whitelist = cls.load_whitelist()
        
        # Normalize URL for comparison (remove trailing slashes)
        normalized_url = url.rstrip("/")
        
        # Check for exact match
        for allowed_url in whitelist:
            normalized_allowed = allowed_url.rstrip("/")
            if normalized_url == normalized_allowed:
                return True
            
            # Check if URL starts with allowed URL (for path-based matching)
            if normalized_url.startswith(normalized_allowed):
                return True
        
        return False

    @classmethod
    def reload_whitelist(cls) -> None:
        """Clear the whitelist cache to force reload on next access."""
        cls._whitelist_cache = None
