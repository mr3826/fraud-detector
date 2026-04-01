"""
Account Anomaly Service - detects unusual account characteristics.
"""

from typing import Dict, Any
from datetime import datetime, timedelta


class AccountAnomalyService:
    """
    Analyzes account-level anomalies that could indicate fraud.
    Focuses on account creation patterns, credential changes, and profile anomalies.
    """

    def analyze(self, user_id: str, user_data: Dict[str, Any]) -> float:
        """
        Analyze account for anomalies.

        Args:
            user_id: User identifier
            user_data: User account data

        Returns:
            Account anomaly score (0.0 - 1.0)
        """
        scores = []

        # Check account age
        age_score = self._analyze_account_age(user_data)
        scores.append(age_score)

        # Check credential changes
        credential_score = self._analyze_credential_changes(user_data)
        scores.append(credential_score)

        # Check location changes
        location_score = self._analyze_location_changes(user_data)
        scores.append(location_score)

        # Check device changes
        device_score = self._analyze_device_changes(user_data)
        scores.append(device_score)

        # Check profile completeness
        profile_score = self._analyze_profile_completeness(user_data)
        scores.append(profile_score)

        return sum(scores) / len(scores) if scores else 0.0

    def _analyze_account_age(self, user_data: Dict[str, Any]) -> float:
        """Check if account is suspiciously new."""
        created_at = user_data.get("created_at")
        if not created_at:
            return 0.3

        try:
            creation_date = datetime.fromisoformat(created_at)
            account_age_days = (datetime.utcnow() - creation_date).days

            # Very new account (< 1 day) - highly suspicious
            if account_age_days == 0:
                return 0.8

            # New account (1-7 days)
            if account_age_days <= 7:
                return 0.6

            # Relatively new (1-4 weeks)
            if account_age_days <= 28:
                return 0.3

            # Established account
            return 0.0

        except (ValueError, AttributeError):
            return 0.3

    def _analyze_credential_changes(self, user_data: Dict[str, Any]) -> float:
        """Check for suspicious credential change patterns."""
        login_history = user_data.get("login_history", [])
        password_changes = user_data.get("password_changes", [])

        score = 0.0

        # Multiple failed login attempts
        failed_logins = sum(
            1 for login in login_history[-10:] if not login.get("successful", True)
        )
        if failed_logins >= 5:
            score += 0.3

        # Recent password changes
        if password_changes:
            try:
                last_change = datetime.fromisoformat(password_changes[-1])
                hours_since_change = (datetime.utcnow() - last_change).total_seconds() / 3600

                # Password changed in last hour - suspicious if combined with other factors
                if hours_since_change < 1:
                    score += 0.2

                # Multiple password changes in a day
                recent_changes = sum(
                    1
                    for change in password_changes
                    if (datetime.utcnow() - datetime.fromisoformat(change)).total_seconds()
                    < 86400
                )
                if recent_changes > 3:
                    score += 0.3

            except (ValueError, AttributeError, IndexError):
                pass

        return min(1.0, score)

    def _analyze_location_changes(self, user_data: Dict[str, Any]) -> float:
        """Check for impossible or suspicious location changes."""
        login_history = user_data.get("login_history", [])
        if len(login_history) < 2:
            return 0.0

        score = 0.0
        locations = []

        for login in login_history[-10:]:  # Last 10 logins
            if location := login.get("location"):
                locations.append(location)

        if len(locations) >= 2:
            # Check if too many different locations in short time
            if len(set(locations)) > 5:
                score += 0.4

            # Check for rapid location changes (possible account compromise)
            unique_recent = len(set(locations[-3:]))
            if unique_recent == 3:
                score += 0.2

        return min(1.0, score)

    def _analyze_device_changes(self, user_data: Dict[str, Any]) -> float:
        """Check for suspicious device changes."""
        login_history = user_data.get("login_history", [])
        if len(login_history) < 2:
            return 0.0

        devices = []
        for login in login_history[-10:]:  # Last 10 logins
            if device := login.get("device_id"):
                devices.append(device)

        if not devices:
            return 0.0

        unique_devices = len(set(devices))
        total_logins = len(devices)

        # Suspicious if many different devices
        if unique_devices > total_logins * 0.7:
            return 0.5

        # Suspicious if new device appears suddenly
        if unique_devices > 3 and total_logins > 5:
            return 0.3

        return 0.0

    def _analyze_profile_completeness(self, user_data: Dict[str, Any]) -> float:
        """Check if profile is suspiciously incomplete or generic."""
        score = 0.0

        # Missing email verification
        if not user_data.get("email_verified"):
            score += 0.2

        # Missing phone verification
        if not user_data.get("phone_verified"):
            score += 0.1

        # Generic profile info
        profile_info = user_data.get("profile", {})
        if not profile_info.get("display_name") or profile_info.get("display_name") == "User":
            score += 0.2

        # No profile picture
        if not profile_info.get("avatar_url"):
            score += 0.15

        # Default/placeholder description
        description = profile_info.get("bio", "")
        if not description or len(description) < 10:
            score += 0.15

        return min(1.0, score)
