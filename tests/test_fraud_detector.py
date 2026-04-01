"""
Unit tests for Fraud Detector.
"""

import pytest
from datetime import datetime, timedelta
from src.fraud_detector import FraudDetector, Config
from src.fraud_detector.helpers.validators import Validators


class TestValidators:
    """Test input validation."""

    def test_validate_user_id_valid(self):
        """Test valid user_id."""
        validators = Validators()
        validators.validate_user_id("user_123")  # Should not raise

    def test_validate_user_id_empty(self):
        """Test empty user_id."""
        validators = Validators()
        with pytest.raises(ValueError):
            validators.validate_user_id("")

    def test_validate_user_data_valid(self):
        """Test valid user_data."""
        validators = Validators()
        validators.validate_user_data({"activities": []})  # Should not raise

    def test_validate_user_data_empty(self):
        """Test empty user_data."""
        validators = Validators()
        with pytest.raises(ValueError):
            validators.validate_user_data({})

    def test_validate_timestamp(self):
        """Test timestamp validation."""
        validators = Validators()
        valid_ts = datetime.utcnow().isoformat()
        assert validators.validate_timestamp(valid_ts) is True
        assert validators.validate_timestamp("invalid") is False


class TestConfig:
    """Test configuration."""

    def test_config_defaults(self):
        """Test default config values."""
        config = Config()
        assert config.get("base_score_threshold") == 0.5
        assert config.get("high_risk_threshold") == 0.8

    def test_config_override(self):
        """Test config override."""
        config = Config({"base_score_threshold": 0.7})
        assert config.get("base_score_threshold") == 0.7
        assert config.get("high_risk_threshold") == 0.8


class TestFraudDetector:
    """Test fraud detector."""

    def get_sample_user_data(self, is_suspicious=False):
        """Create sample user data."""
        if is_suspicious:
            return {
                "id": "user_suspicious",
                "created_at": datetime.utcnow().isoformat(),
                "email_verified": False,
                "activities": [
                    {
                        "timestamp": (
                            datetime.utcnow() - timedelta(seconds=i * 2)
                        ).isoformat(),
                        "action": "post_content",
                    }
                    for i in range(100)
                ],
                "recent_contents": [
                    {"text": "spam " * 10, "likes_count": 0} for _ in range(10)
                ],
                "login_history": [
                    {"successful": i % 2 == 0, "location": f"loc_{i}", "device_id": f"dev_{i}"}
                    for i in range(10)
                ],
                "password_changes": [
                    (datetime.utcnow() - timedelta(minutes=i * 10)).isoformat()
                    for i in range(5)
                ],
            }
        else:
            return {
                "id": "user_normal",
                "created_at": (datetime.utcnow() - timedelta(days=30)).isoformat(),
                "email_verified": True,
                "activities": [
                    {"timestamp": (datetime.utcnow() - timedelta(hours=i)).isoformat(), "action": "post_content"}
                    for i in range(10)
                ],
                "recent_contents": [
                    {"text": "Great content!", "likes_count": 5} for _ in range(3)
                ],
                "login_history": [
                    {"successful": True, "location": "Home", "device_id": "device_1"}
                    for _ in range(5)
                ],
                "password_changes": [],
            }

    def test_analyze_normal_user(self):
        """Test analysis of normal user."""
        detector = FraudDetector()
        user_data = self.get_sample_user_data(is_suspicious=False)

        result = detector.analyze_user("user_normal", user_data)

        assert result["user_id"] == "user_normal"
        assert 0.0 <= result["fraud_score"] <= 1.0
        assert result["risk_level"] in ["low", "medium", "high", "critical"]
        assert isinstance(result["is_flagged"], bool)
        assert isinstance(result["is_high_risk"], bool)

    def test_analyze_suspicious_user(self):
        """Test analysis of suspicious user."""
        detector = FraudDetector()
        user_data = self.get_sample_user_data(is_suspicious=True)

        result = detector.analyze_user("user_suspicious", user_data)

        assert result["fraud_score"] > 0.3  # Should have elevated fraud score
        assert result["risk_level"] in ["medium", "high", "critical"]  # Should be elevated risk

    def test_analyze_activity_normal(self):
        """Test analysis of normal activity."""
        detector = FraudDetector()

        result = detector.analyze_activity(
            "user_123",
            {
                "action": "post_content",
                "timestamp": datetime.utcnow().isoformat(),
                "time_since_last_activity_seconds": 300,
            },
        )

        assert result["anomaly_detected"] is False
        assert result["anomaly_score"] < 0.3

    def test_analyze_activity_suspicious(self):
        """Test analysis of suspicious activity."""
        detector = FraudDetector()

        result = detector.analyze_activity(
            "user_123",
            {
                "action": "bulk_delete",
                "timestamp": datetime.utcnow().isoformat(),
                "time_since_last_activity_seconds": 1,
                "item_count": 500,
            },
        )

        assert result["anomaly_detected"] is True
        assert result["anomaly_score"] > 0.3

    def test_batch_analyze(self):
        """Test batch analysis."""
        detector = FraudDetector()
        users = [
            self.get_sample_user_data(is_suspicious=False) for _ in range(3)
        ] + [self.get_sample_user_data(is_suspicious=True) for _ in range(2)]

        results = detector.batch_analyze(users)

        assert len(results) == 5
        assert all("fraud_score" in r for r in results)

    def test_risk_summary(self):
        """Test risk summary generation."""
        detector = FraudDetector()
        users = [
            self.get_sample_user_data(is_suspicious=False) for _ in range(3)
        ] + [self.get_sample_user_data(is_suspicious=True) for _ in range(2)]

        results = detector.batch_analyze(users)
        summary = detector.get_risk_summary(results)

        assert summary["total_users"] == 5
        assert summary["average_fraud_score"] > 0
        assert "flagged_count" in summary


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
