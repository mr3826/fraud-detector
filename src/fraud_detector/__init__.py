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
