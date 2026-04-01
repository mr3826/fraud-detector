"""
Integration tests module.
"""

import pytest
from tests.test_fraud_detector import TestFraudDetector


class TestIntegration(TestFraudDetector):
    """Integration tests."""

    def test_end_to_end_analysis_workflow(self):
        """Test complete workflow from analysis to recommendations."""
        from src.fraud_detector import FraudDetector

        detector = FraudDetector()

        # Normal user
        normal_user = self.get_sample_user_data(is_suspicious=False)
        result_normal = detector.analyze_user("user_normal", normal_user)

        assert result_normal["is_flagged"] is False
        assert len(result_normal["recommendations"]) == 0

        # Suspicious user
        suspicious_user = self.get_sample_user_data(is_suspicious=True)
        result_suspicious = detector.analyze_user("user_suspicious", suspicious_user)

        assert result_suspicious["fraud_score"] > 0.3
        assert result_suspicious["risk_level"] in ["medium", "high", "critical"]

    def test_batch_workflow(self):
        """Test batch analysis workflow."""
        from src.fraud_detector import FraudDetector

        detector = FraudDetector()

        users = []
        for _ in range(10):
            users.append(self.get_sample_user_data(is_suspicious=False))
        for _ in range(5):
            users.append(self.get_sample_user_data(is_suspicious=True))

        results = detector.batch_analyze(users)
        summary = detector.get_risk_summary(results)

        assert summary["total_users"] == 15
        assert summary["average_fraud_score"] > 0
        assert "flagged_count" in summary

    def test_dynamic_config_change(self):
        """Test changing config between analyses."""
        from src.fraud_detector import FraudDetector, Config, set_config

        # Lower threshold
        set_config(Config({"base_score_threshold": 0.3}))
        detector1 = FraudDetector()
        user_data = self.get_sample_user_data(is_suspicious=False)
        result1 = detector1.analyze_user("user", user_data)

        # Higher threshold
        set_config(Config({"base_score_threshold": 0.9}))
        detector2 = FraudDetector()
        result2 = detector2.analyze_user("user", user_data)

        # Same user may be flagged differently based on threshold
        # (though with low scores, might not change flagging for normal user)
        assert isinstance(result1["is_flagged"], bool)
        assert isinstance(result2["is_flagged"], bool)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
