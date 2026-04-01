"""
Validators module - validates input data for Fraud Detector.
"""

from typing import Dict, Any
from datetime import datetime


class Validators:
    """Input validation for fraud detector."""

    def validate_user_id(self, user_id: str) -> None:
        """
        Validate user_id format.

        Args:
            user_id: User identifier

        Raises:
            ValueError: If user_id is invalid
        """
        if not user_id or not isinstance(user_id, str):
            raise ValueError("user_id must be a non-empty string")

        if len(user_id) > 255:
            raise ValueError("user_id must be less than 255 characters")

    def validate_user_data(self, user_data: Dict[str, Any]) -> None:
        """
        Validate user_data structure.

        Args:
            user_data: User information dictionary

        Raises:
            ValueError: If user_data is invalid
        """
        if not isinstance(user_data, dict):
            raise ValueError("user_data must be a dictionary")

        if not user_data:
            raise ValueError("user_data cannot be empty")

    def validate_activity_data(self, activity_data: Dict[str, Any]) -> None:
        """
        Validate activity_data structure.

        Args:
            activity_data: Activity details dictionary

        Raises:
            ValueError: If activity_data is invalid
        """
        if not isinstance(activity_data, dict):
            raise ValueError("activity_data must be a dictionary")

        if "action" not in activity_data:
            raise ValueError("activity_data must contain 'action' field")

    @staticmethod
    def validate_timestamp(timestamp: str) -> bool:
        """
        Validate ISO format timestamp.

        Args:
            timestamp: Timestamp string

        Returns:
            True if valid, False otherwise
        """
        try:
            datetime.fromisoformat(timestamp)
            return True
        except (ValueError, TypeError):
            return False
