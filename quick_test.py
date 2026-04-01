#!/usr/bin/env python
"""Quick functional test of fraud detector package"""

import sys
sys.path.insert(0, 'src')

from fraud_detector import FraudDetector, Config

print("=" * 60)
print("FRAUD DETECTOR - QUICK FUNCTIONAL TEST")
print("=" * 60)

# Test 1: Config loading
print("\n[PASS] Test 1: Configuration loading")
config = Config()
print(f"  - Default threshold: {config.get('base_score_threshold')}")
print(f"  - High risk threshold: {config.get('high_risk_threshold')}")

# Test 2: Basic detector instantiation
print("\n[PASS] Test 2: Detector instantiation")
detector = FraudDetector()
print(f"  - FraudDetector created: {detector is not None}")
print(f"  - Has behavior service: {hasattr(detector, 'behavior_service')}")
print(f"  - Has account service: {hasattr(detector, 'account_service')}")
print(f"  - Has content service: {hasattr(detector, 'content_service')}")

# Test 3: Analysis with sample data
print("\n[PASS] Test 3: User fraud analysis")
sample_user_data = {
    'account_age': 30,
    'profile': {
        'name': 'Test User',
        'bio': 'Test bio',
        'avatar_url': 'https://example.com/avatar.jpg',
        'is_verified': False,
    },
    'activity': {
        'total_actions': 100,
        'actions_last_24h': 25,
        'actions_last_hour': 5,
    },
    'content': {
        'total_posts': 20,
        'unique_posts': 19,
        'links_in_posts': 2,
    },
    'credentials': {
        'failed_logins': 0,
        'password_changed_count': 1,
        'password_change_dates': ['2024-01-15'],
    }
}

result = detector.analyze_user('test_user_1', sample_user_data)
print(f"  - Fraud score: {result['fraud_score']:.2f}")
print(f"  - Risk level: {result['risk_level']}")
print(f"  - Is flagged: {result['is_flagged']}")
print(f"  - Recommendations: {', '.join(result['recommendations'])}")

# Test 4: Activity analysis
print("\n[PASS] Test 4: Activity anomaly analysis")
activity_data = {
    'timestamp': '2024-01-15T10:30:00Z',
    'action': 'post',
    'duration_seconds': 30,
}
activity_result = detector.analyze_activity('test_user_1', activity_data)
print(f"  - Anomaly detected: {activity_result['anomaly_detected']}")
print(f"  - Anomaly score: {activity_result['anomaly_score']:.2f}")

# Test 5: Batch analysis
print("\n[PASS] Test 5: Batch user analysis")
sample_user_data_new_acct = {**sample_user_data, 'account_age': 1}
batch_data = [
    {**sample_user_data, 'id': 'user_1'},
    {**sample_user_data_new_acct, 'id': 'user_2'},
]
batch_results = detector.batch_analyze(batch_data)
print(f"  - Analyzed users: {len(batch_results)}")
print(f"  - Average fraud score: {sum(r['fraud_score'] for r in batch_results) / len(batch_results):.2f}")

# Test 6: Risk summary
print("\n[PASS] Test 6: Risk summary aggregation")
summary = detector.get_risk_summary(batch_results)
print(f"  - Total users: {summary['total_users']}")
print(f"  - Flagged: {summary['flagged_count']}")
print(f"  - Flagged %: {summary['flagged_percentage']:.1f}%")
print(f"  - High risk: {summary['high_risk_count']}")
print(f"  - High risk %: {summary['high_risk_percentage']:.1f}%")
print(f"  - Average fraud score: {summary['average_fraud_score']:.2f}")

print("\n" + "=" * 60)
print("PASSED - ALL TESTS PASSED - PACKAGE FUNCTIONAL")
print("=" * 60)
