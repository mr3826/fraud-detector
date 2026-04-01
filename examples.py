"""
Example usage of Fraud Detector library.
"""

from src.fraud_detector import FraudDetector
from datetime import datetime, timedelta
import json


def example_basic_analysis():
    """Basic user analysis example."""
    print("=" * 60)
    print("EXAMPLE 1: Basic User Analysis")
    print("=" * 60)

    detector = FraudDetector()

    # Create sample user data
    user_data = {
        "id": "user_123",
        "created_at": (datetime.utcnow() - timedelta(days=30)).isoformat(),
        "email_verified": True,
        "phone_verified": True,
        "profile": {
            "display_name": "John Developer",
            "bio": "Building amazing things",
            "avatar_url": "https://example.com/avatar.jpg",
        },
        "activities": [
            {"timestamp": (datetime.utcnow() - timedelta(hours=i)).isoformat(), "action": "post_content"}
            for i in range(15)
        ]
        + [
            {"timestamp": (datetime.utcnow() - timedelta(hours=i)).isoformat(), "action": "like"}
            for i in range(10)
        ],
        "recent_contents": [
            {
                "text": f"Great content about topic {i}!",
                "likes_count": 5 + i,
                "shares_count": 2,
                "comments_count": 1,
                "views_count": 50 + i * 10,
            }
            for i in range(5)
        ],
        "login_history": [
            {
                "timestamp": (datetime.utcnow() - timedelta(days=i)).isoformat(),
                "successful": True,
                "location": "New York",
                "device_id": "device_1",
            }
            for i in range(10)
        ],
        "password_changes": [],
    }

    result = detector.analyze_user("user_123", user_data)
    print("Analysis Result:")
    print(json.dumps(result, indent=2))
    print()


def example_suspicious_user():
    """Analyze a suspicious user."""
    print("=" * 60)
    print("EXAMPLE 2: Suspicious User Analysis")
    print("=" * 60)

    detector = FraudDetector()

    # Create suspicious user data
    suspicious_user_data = {
        "id": "user_suspicious",
        "created_at": datetime.utcnow().isoformat(),  # Brand new account
        "email_verified": False,
        "phone_verified": False,
        "profile": {
            "display_name": "User",  # Generic name
            "bio": "",  # No bio
            "avatar_url": None,  # No avatar
        },
        "activities": [
            {
                "timestamp": (datetime.utcnow() - timedelta(seconds=i * 3)).isoformat(),
                "action": "post_content",
            }
            for i in range(150)  # Lots of rapid-fire activity
        ],
        "recent_contents": [
            {
                "text": "Check this link: https://spam.com/malware https://spam.com/virus",
                "likes_count": 0,
                "shares_count": 0,
                "comments_count": 0,
                "views_count": 5,
            }
        ]
        * 20,  # Repetitive spam content
        "login_history": [
            {
                "timestamp": (datetime.utcnow() - timedelta(hours=i)).isoformat(),
                "successful": i % 2 == 0,  # Multiple failed logins
                "location": ["Tokyo", "New York", "London"][i % 3],  # Different locations
                "device_id": f"device_{i}",  # Different devices
            }
            for i in range(15)
        ],
        "password_changes": [
            (datetime.utcnow() - timedelta(minutes=i * 15)).isoformat() for i in range(5)
        ],  # Multiple password changes in short time
    }

    result = detector.analyze_user("user_suspicious", suspicious_user_data)
    print("Analysis Result:")
    print(json.dumps(result, indent=2))
    print()


def example_activity_analysis():
    """Analyze specific activities."""
    print("=" * 60)
    print("EXAMPLE 3: Specific Activity Analysis")
    print("=" * 60)

    detector = FraudDetector()

    activities = [
        {
            "action": "normal_post",
            "timestamp": datetime.utcnow().isoformat(),
            "time_since_last_activity_seconds": 300,
            "item_count": 1,
        },
        {
            "action": "bulk_delete",
            "timestamp": datetime.utcnow().isoformat(),
            "time_since_last_activity_seconds": 2,
            "item_count": 200,
        },
        {
            "action": "change_permissions",
            "timestamp": datetime.utcnow().isoformat(),
            "time_since_last_activity_seconds": 1,
            "item_count": 1,
        },
    ]

    for activity in activities:
        print(f"\nAnalyzing activity: {activity['action']}")
        result = detector.analyze_activity("user_123", activity)
        print(json.dumps(result, indent=2))


def example_batch_analysis():
    """Batch analyze multiple users."""
    print("=" * 60)
    print("EXAMPLE 4: Batch Analysis")
    print("=" * 60)

    detector = FraudDetector()

    users = []
    for i in range(5):
        users.append(
            {
                "id": f"user_{i}",
                "created_at": (
                    datetime.utcnow() - timedelta(days=30 - i * 5)
                ).isoformat(),
                "email_verified": i < 3,
                "activities": [
                    {
                        "timestamp": (datetime.utcnow() - timedelta(hours=j)).isoformat(),
                        "action": "post_content",
                    }
                    for j in range(10 + i * 5)
                ],
                "recent_contents": [
                    {"text": f"Content {j}", "likes_count": 5 + j}
                    for j in range(3 + i)
                ],
                "login_history": [
                    {
                        "timestamp": (
                            datetime.utcnow() - timedelta(days=j)
                        ).isoformat(),
                        "successful": True,
                        "location": "Home",
                        "device_id": "device_1",
                    }
                    for j in range(5)
                ],
                "password_changes": [],
            }
        )

    results = detector.batch_analyze(users)
    summary = detector.get_risk_summary(results)

    print("\nBatch Analysis Summary:")
    print(json.dumps(summary, indent=2))

    print("\nDetailed Results:")
    for result in results:
        print(f"\nUser {result['user_id']}: Score={result['fraud_score']:.3f}, Risk={result['risk_level']}")


if __name__ == "__main__":
    example_basic_analysis()
    example_suspicious_user()
    example_activity_analysis()
    example_batch_analysis()
