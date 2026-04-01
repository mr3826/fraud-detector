"""
Behavior Analysis Service - detects anomalies in user activity patterns.
"""

from typing import Dict, Any, List
from datetime import datetime, timedelta


class BehaviorAnalysisService:
    """
    Analyzes user behavior patterns to detect anomalies.
    Looks for unusual activity patterns that could indicate fraud.
    """

    def analyze(self, user_id: str, user_data: Dict[str, Any]) -> float:
        """
        Analyze overall user behavior.

        Args:
            user_id: User identifier
            user_data: User activity data

        Returns:
            Behavior anomaly score (0.0 - 1.0)
        """
        scores = []

        # Analyze activity frequency
        activity_freq_score = self._analyze_activity_frequency(user_data)
        scores.append(activity_freq_score)

        # Analyze temporal patterns
        temporal_score = self._analyze_temporal_patterns(user_data)
        scores.append(temporal_score)

        # Analyze engagement velocity
        velocity_score = self._analyze_velocity(user_data)
        scores.append(velocity_score)

        # Analyze consistency
        consistency_score = self._analyze_consistency(user_data)
        scores.append(consistency_score)

        # Return average score
        return sum(scores) / len(scores) if scores else 0.0

    def analyze_activity(
        self, user_id: str, activity_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze a specific activity for anomalies.

        Args:
            user_id: User identifier
            activity_data: Single activity details

        Returns:
            Dictionary with anomaly detection results
        """
        indicators = []
        anomaly_score = 0.0

        # Check for rapid-fire activities
        if activity_data.get("time_since_last_activity_seconds", 0) < 5:
            indicators.append("rapid_activity")
            anomaly_score += 0.2

        # Check for unusual action types
        if self._is_suspicious_action(activity_data.get("action")):
            indicators.append("suspicious_action")
            anomaly_score += 0.15

        # Check for bulk operations
        if activity_data.get("item_count", 0) > 100:
            indicators.append("bulk_operation")
            anomaly_score += 0.15

        # Check for off-peak activity
        if self._is_off_peak_activity(activity_data.get("timestamp")):
            indicators.append("off_peak_activity")
            anomaly_score += 0.1

        return {
            "anomaly_detected": anomaly_score > 0.3,
            "score": min(1.0, anomaly_score),
            "indicators": indicators,
        }

    def _analyze_activity_frequency(self, user_data: Dict[str, Any]) -> float:
        """Analyze if user activity frequency is unusual."""
        activities = user_data.get("activities", [])
        if not activities:
            return 0.3  # Suspicious if no activities

        # Get activities in last 24 hours
        now = datetime.utcnow()
        yesterday = now - timedelta(hours=24)

        recent_activities = [
            a
            for a in activities
            if datetime.fromisoformat(a.get("timestamp", "")).replace(tzinfo=None)
            > yesterday
        ]

        # Unusual if >100 activities in 24 hours
        if len(recent_activities) > 100:
            return min(1.0, len(recent_activities) / 100 * 0.5)

        # Normal if 1-50 activities
        if 1 <= len(recent_activities) <= 50:
            return 0.1

        # Suspicious if 51-100
        if 51 <= len(recent_activities) <= 100:
            return 0.3

        return 0.0

    def _analyze_temporal_patterns(self, user_data: Dict[str, Any]) -> float:
        """Analyze temporal patterns in user activity."""
        activities = user_data.get("activities", [])
        if len(activities) < 2:
            return 0.2

        # Calculate time gaps between activities
        timestamps = []
        for activity in activities[-20:]:  # Last 20 activities
            try:
                ts = datetime.fromisoformat(activity.get("timestamp", ""))
                timestamps.append(ts)
            except (ValueError, KeyError):
                continue

        if len(timestamps) < 2:
            return 0.0

        timestamps.sort()
        gaps = [
            (timestamps[i + 1] - timestamps[i]).total_seconds()
            for i in range(len(timestamps) - 1)
        ]

        avg_gap = sum(gaps) / len(gaps) if gaps else 0
        min_gap = min(gaps) if gaps else 0

        # Suspicious if average gap is very small (bot-like)
        if avg_gap < 10:  # Less than 10 seconds average
            return 0.6

        # Suspicious if some activities are too close
        if min_gap < 2:  # Less than 2 seconds
            return 0.4

        return 0.0

    def _analyze_velocity(self, user_data: Dict[str, Any]) -> float:
        """Analyze velocity of user actions - sudden spikes."""
        activities = user_data.get("activities", [])
        if len(activities) < 10:
            return 0.0

        # Check last 10 activities vs previous 10
        current_10 = activities[-10:]
        previous_10 = activities[-20:-10] if len(activities) >= 20 else []

        if not previous_10:
            return 0.0

        # Calculate time spans
        current_span = (
            (
                datetime.fromisoformat(current_10[-1].get("timestamp", ""))
                - datetime.fromisoformat(current_10[0].get("timestamp", ""))
            ).total_seconds()
            if current_10
            else 0
        )
        previous_span = (
            (
                datetime.fromisoformat(previous_10[-1].get("timestamp", ""))
                - datetime.fromisoformat(previous_10[0].get("timestamp", ""))
            ).total_seconds()
            if previous_10
            else 1
        )

        if previous_span == 0:
            return 0.0

        velocity_ratio = current_span / previous_span

        # Suspicious if current velocity is 5x faster
        if velocity_ratio < 0.2:
            return 0.5

        # Suspicious if current velocity is 3x faster
        if velocity_ratio < 0.33:
            return 0.3

        return 0.0

    def _analyze_consistency(self, user_data: Dict[str, Any]) -> float:
        """Analyze consistency of user behavior."""
        activities = user_data.get("activities", [])
        if len(activities) < 5:
            return 0.1

        # Get action types
        action_types = [a.get("action") for a in activities[-20:]]
        if not action_types:
            return 0.0

        # Calculate diversity
        unique_actions = len(set(action_types))
        total_actions = len(action_types)

        diversity_ratio = unique_actions / total_actions

        # Suspicious if too much diversity (jumping between different actions)
        if diversity_ratio > 0.8:
            return 0.3

        # Suspicious if no diversity (repetitive bot-like behavior)
        if diversity_ratio < 0.1:
            return 0.4

        return 0.0

    def _is_suspicious_action(self, action: str) -> bool:
        """Check if action type is inherently suspicious."""
        suspicious_actions = [
            "bulk_delete",
            "export_all",
            "change_permissions",
            "disable_2fa",
            "transfer_funds",
            "admin_override",
        ]
        return action in suspicious_actions

    def _is_off_peak_activity(self, timestamp: str) -> bool:
        """Check if activity occurs during off-peak hours."""
        if not timestamp:
            return False

        try:
            dt = datetime.fromisoformat(timestamp)
            hour = dt.hour

            # Flag activities between 2 AM - 5 AM as off-peak
            return 2 <= hour < 5
        except (ValueError, AttributeError):
            return False
