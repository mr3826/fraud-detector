"""
Main Fraud Detector class - orchestrates all fraud detection services.
"""

from typing import Dict, Any, List
from datetime import datetime
from .services.behavior_analysis import BehaviorAnalysisService
from .services.account_anomaly import AccountAnomalyService
from .services.content_pattern import ContentPatternService
from .helpers.validators import Validators
from .config import get_config


class FraudDetector:
    """
    Main Fraud Detector orchestrator.
    Combines multiple fraud detection services to provide comprehensive analysis.
    """

    def __init__(self):
        """Initialize the Fraud Detector with all services."""
        self.config = get_config()
        self.behavior_service = BehaviorAnalysisService()
        self.account_service = AccountAnomalyService()
        self.content_service = ContentPatternService()
        self.validators = Validators()

    def analyze_user(self, user_id: str, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Comprehensive user fraud analysis.

        Args:
            user_id: Unique user identifier
            user_data: Dictionary containing user information

        Returns:
            Dictionary with fraud scores and risk assessment
        """
        # Validate input
        self.validators.validate_user_id(user_id)
        self.validators.validate_user_data(user_data)

        # Run parallel analyses
        behavior_score = self.behavior_service.analyze(user_id, user_data)
        account_score = self.account_service.analyze(user_id, user_data)
        content_score = self.content_service.analyze(user_id, user_data)

        # Calculate weighted fraud score
        fraud_score = self._calculate_fraud_score(
            behavior_score, account_score, content_score
        )

        # Determine risk level
        risk_level = self._determine_risk_level(fraud_score)

        return {
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat(),
            "fraud_score": fraud_score,
            "risk_level": risk_level,
            "scores": {
                "behavior": behavior_score,
                "account": account_score,
                "content": content_score,
            },
            "is_flagged": fraud_score >= self.config.get("base_score_threshold"),
            "is_high_risk": fraud_score >= self.config.get("high_risk_threshold"),
            "recommendations": self._get_recommendations(fraud_score, risk_level),
        }

    def analyze_activity(
        self, user_id: str, activity_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze a specific user activity for fraud indicators.

        Args:
            user_id: User identifier
            activity_data: Activity details (action, timestamp, metadata)

        Returns:
            Fraud analysis result for the activity
        """
        self.validators.validate_activity_data(activity_data)

        behavior_anomaly = self.behavior_service.analyze_activity(
            user_id, activity_data
        )

        return {
            "user_id": user_id,
            "activity_type": activity_data.get("action"),
            "anomaly_detected": behavior_anomaly["anomaly_detected"],
            "anomaly_score": behavior_anomaly["score"],
            "indicators": behavior_anomaly.get("indicators", []),
        }

    def batch_analyze(self, users_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Analyze multiple users in batch.

        Args:
            users_data: List of user data dictionaries

        Returns:
            List of fraud analysis results
        """
        results = []
        for user_data in users_data:
            user_id = user_data.get("id")
            if user_id:
                result = self.analyze_user(user_id, user_data)
                results.append(result)
        return results

    def get_risk_summary(self, users_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate summary statistics from multiple analysis results.

        Args:
            users_results: List of analysis results

        Returns:
            Summary statistics
        """
        if not users_results:
            return {
                "total_users": 0,
                "flagged_count": 0,
                "high_risk_count": 0,
                "average_fraud_score": 0.0,
            }

        flagged = sum(1 for r in users_results if r.get("is_flagged"))
        high_risk = sum(1 for r in users_results if r.get("is_high_risk"))
        avg_score = (
            sum(r.get("fraud_score", 0) for r in users_results) / len(users_results)
        )

        return {
            "total_users": len(users_results),
            "flagged_count": flagged,
            "high_risk_count": high_risk,
            "flagged_percentage": (flagged / len(users_results)) * 100,
            "high_risk_percentage": (high_risk / len(users_results)) * 100,
            "average_fraud_score": round(avg_score, 3),
        }

    def _calculate_fraud_score(self, behavior: float, account: float, content: float) -> float:
        """
        Calculate weighted fraud score from multiple dimensions.

        Scoring:
            - Behavior anomalies: 40% weight
            - Account anomalies: 35% weight
            - Content patterns: 25% weight
        """
        weights = {"behavior": 0.4, "account": 0.35, "content": 0.25}
        fraud_score = (
            (behavior * weights["behavior"])
            + (account * weights["account"])
            + (content * weights["content"])
        )
        return min(1.0, max(0.0, fraud_score))  # Clamp between 0 and 1

    def _determine_risk_level(self, fraud_score: float) -> str:
        """
        Determine risk level based on fraud score.

        Levels:
            - low: < 0.33
            - medium: 0.33 - 0.66
            - high: 0.66 - 0.8
            - critical: >= 0.8
        """
        if fraud_score >= 0.8:
            return "critical"
        elif fraud_score >= 0.66:
            return "high"
        elif fraud_score >= 0.33:
            return "medium"
        else:
            return "low"

    def _get_recommendations(self, fraud_score: float, risk_level: str) -> List[str]:
        """
        Get action recommendations based on fraud score and risk level.
        """
        recommendations = []

        if fraud_score >= self.config.get("high_risk_threshold"):
            recommendations.append("Flag for immediate manual review")
            recommendations.append("Consider temporary account suspension")
            recommendations.append("Review recent activities and related accounts")
        elif fraud_score >= 0.66:
            recommendations.append("Increase monitoring and logging")
            recommendations.append("Require additional verification on next action")
            recommendations.append("Review account history for patterns")
        elif fraud_score >= 0.33:
            recommendations.append("Add to watch list")
            recommendations.append("Monitor for escalation patterns")

        return recommendations
