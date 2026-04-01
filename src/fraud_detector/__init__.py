"""
Fraud Detector - Python library for detecting user behavior anomalies.
A flexible, modular fraud detection framework for content moderation platforms.
"""

__version__ = "1.0.0"
__author__ = "Your Organization"
__license__ = "GPL-3.0"

from .fraud_detector import FraudDetector
from .config import Config

__all__ = ["FraudDetector", "Config"]

# Global config instance for dynamic configuration
_global_config = None

def set_config(config):
    """Set global configuration for fraud detector."""
    global _global_config
    _global_config = config

def get_config():
    """Get global configuration."""
    return _global_config
