"""
Configuration module for Fraud Detector.
Handles all configuration from environment variables and config files.
"""

import os
from typing import Dict, Any, Optional


class Config:
    """
    Configuration handler for Fraud Detector.
    Loads settings from environment variables and default config.
    """

    # Default configuration
    _defaults = {
        "base_score_threshold": 0.5,
        "high_risk_threshold": 0.8,
        "cache_ttl_seconds": 3600,
        "max_history_days": 90,
        "enable_ml_analysis": False,
    }

    def __init__(self, config_dict: Optional[Dict[str, Any]] = None):
        """
        Initialize configuration.

        Args:
            config_dict: Optional dictionary to override defaults
        """
        self.config = {**self._defaults}
        if config_dict:
            self.config.update(config_dict)
        self._load_from_env()

    def _load_from_env(self):
        """Load configuration from environment variables."""
        env_mappings = {
            "FRAUD_DETECTOR_THRESHOLD": "base_score_threshold",
            "FRAUD_DETECTOR_HIGH_RISK": "high_risk_threshold",
            "FRAUD_DETECTOR_CACHE_TTL": "cache_ttl_seconds",
            "FRAUD_DETECTOR_HISTORY_DAYS": "max_history_days",
            "FRAUD_DETECTOR_ML_ENABLED": "enable_ml_analysis",
        }

        for env_key, config_key in env_mappings.items():
            value = os.getenv(env_key)
            if value:
                # Convert to appropriate type
                if config_key.endswith("_seconds") or config_key.endswith("_days"):
                    self.config[config_key] = int(value)
                elif config_key.endswith("_threshold"):
                    self.config[config_key] = float(value)
                elif config_key.endswith("_enabled"):
                    self.config[config_key] = value.lower() in ["true", "1", "yes"]
                else:
                    self.config[config_key] = value

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a config value.

        Args:
            key: Configuration key
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        return self.config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """
        Set a config value.

        Args:
            key: Configuration key
            value: Configuration value
        """
        self.config[key] = value

    def to_dict(self) -> Dict[str, Any]:
        """Get all configuration as dictionary."""
        return self.config.copy()


# Global config instance
_global_config = Config()


def get_config() -> Config:
    """Get the global configuration instance."""
    return _global_config


def set_config(config: Config) -> None:
    """Set the global configuration instance."""
    global _global_config
    _global_config = config
