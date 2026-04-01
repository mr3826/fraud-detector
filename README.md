# Fraud Detector - Python Fraud Detection Library

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL%203.0-blue.svg)](LICENSE)
[![PyPI](https://img.shields.io/badge/package-PyPI-green)](https://pypi.org)

A flexible, modular fraud detection library for identifying user behavior anomalies in content moderation and community platforms.

## ✨ Features

- **Behavior Analysis** - Detect unusual activity patterns, velocity spikes, and temporal anomalies
- **Account Anomalies** - Identify new accounts, credential changes, location/device inconsistencies
- **Content Patterns** - Flag spam, repetitive content, fake engagement, and low-quality posts
- **Weighted Scoring** - Combines multiple signals into a unified fraud score (0.0 - 1.0)
- **Risk Levels** - Categorizes users into low, medium, high, and critical risk tiers
- **Actionable Recommendations** - Provides specific actions based on risk assessment
- **Batch Processing** - Analyze multiple users efficiently
- **Configurable Thresholds** - Customize behavior via environment variables

## 📦 Installation

### Via pip (After publishing to PyPI)

```bash
pip install fraud-detector
```

### From source

```bash
git clone https://github.com/your-org/fraud-detector.git
cd fraud-detector
pip install -e .
```

## 🚀 Quick Start

### Basic Usage

```python
from fraud_detector import FraudDetector

# Initialize detector
detector = FraudDetector()

# Analyze a user
result = detector.analyze_user('user_123', {
    'id': 'user_123',
    'created_at': '2024-01-15T10:00:00',
    'email_verified': True,
    'activities': [
        {'timestamp': '2024-03-31T14:30:00', 'action': 'post_content'},
        {'timestamp': '2024-03-31T14:35:00', 'action': 'like'},
    ],
    'recent_contents': [
        {'text': 'Great content!', 'likes_count': 5},
    ],
    'login_history': [
        {'successful': True, 'location': 'New York', 'device_id': 'device_1'},
    ]
})

print(result)
# {
#     'user_id': 'user_123',
#     'fraud_score': 0.15,
#     'risk_level': 'low',
#     'is_flagged': False,
#     'is_high_risk': False,
#     'scores': {
#         'behavior': 0.1,
#         'account': 0.2,
#         'content': 0.14
#     },
#     'recommendations': []
# }
```

### Analyze Specific Activity

```python
# Check if a specific action is anomalous
result = detector.analyze_activity('user_123', {
    'action': 'bulk_delete',
    'timestamp': '2024-03-31T14:30:00',
    'item_count': 150,
    'time_since_last_activity_seconds': 2
})

print(result)
# {
#     'user_id': 'user_123',
#     'activity_type': 'bulk_delete',
#     'anomaly_detected': True,
#     'anomaly_score': 0.5,
#     'indicators': ['suspicious_action', 'bulk_operation', 'rapid_activity']
# }
```

### Batch Processing

```python
# Analyze multiple users
users_to_check = [
    {'id': 'user_1', 'created_at': '2024-01-01T00:00:00', ...},
    {'id': 'user_2', 'created_at': '2024-03-30T00:00:00', ...},
    {'id': 'user_3', 'created_at': '2024-03-31T00:00:00', ...},
]

results = detector.batch_analyze(users_to_check)

# Get summary
summary = detector.get_risk_summary(results)
print(summary)
# {
#     'total_users': 3,
#     'flagged_count': 1,
#     'high_risk_count': 0,
#     'flagged_percentage': 33.33,
#     'high_risk_percentage': 0.0,
#     'average_fraud_score': 0.28
# }
```

## ⚙️ Configuration

Configure fraud detector behavior via environment variables:

```bash
# Fraud score threshold for flagging (0.0 - 1.0)
export FRAUD_DETECTOR_THRESHOLD=0.5

# High risk threshold (triggers urgent actions)
export FRAUD_DETECTOR_HIGH_RISK=0.8

# Cache duration for analysis results (seconds)
export FRAUD_DETECTOR_CACHE_TTL=3600

# Maximum history to analyze (days)
export FRAUD_DETECTOR_HISTORY_DAYS=90

# Enable ML-based analysis (experimental)
export FRAUD_DETECTOR_ML_ENABLED=false
```

Or configure programmatically:

```python
from fraud_detector import FraudDetector, Config

config = Config({
    'base_score_threshold': 0.6,
    'high_risk_threshold': 0.85,
    'max_history_days': 60,
})

detector = FraudDetector()
# Config is automatically applied via singleton pattern
```

## 📊 Fraud Score Breakdown

### Risk Levels

| Score Range | Level | Action |
|-------------|-------|--------|
| 0.0 - 0.33 | **Low** | Normal monitoring |
| 0.33 - 0.66 | **Medium** | Enhanced monitoring, require verification |
| 0.66 - 0.80 | **High** | Flag for review, increase logging |
| 0.80 - 1.0 | **Critical** | Immediate action, suspend if needed |

### Score Composition

The fraud score combines three weighted dimensions:

- **Behavior (40%)** - Activity frequency, temporal patterns, velocity, consistency
- **Account (35%)** - Account age, credential changes, location/device changes, profile completeness
- **Content (25%)** - Content diversity, spam patterns, engagement patterns, text quality

## 🛠️ Integration with Easy Moderator App

### Example: Django Integration

```python
# In your Django view
from fraud_detector import FraudDetector
from django.http import JsonResponse

detector = FraudDetector()

def check_user_fraud(request, user_id):
    user = User.objects.get(id=user_id)
    
    # Prepare user data
    user_data = {
        'id': user.id,
        'created_at': user.created_at.isoformat(),
        'email_verified': user.email_verified,
        'activities': list(
            user.activities.values('timestamp', 'action')
        ),
        'recent_contents': list(
            user.posts.values('text', 'likes_count', 'shares_count')
        ),
        'login_history': list(
            user.login_events.values('timestamp', 'location', 'device_id')
        ),
    }
    
    result = detector.analyze_user(user_id, user_data)
    
    if result['is_high_risk']:
        user.flag_for_review()
    
    return JsonResponse(result)
```

### Example: Flask Integration

```python
# In your Flask app
from flask import Flask, jsonify
from fraud_detector import FraudDetector

app = Flask(__name__)
detector = FraudDetector()

@app.route('/api/check-user/<user_id>', methods=['POST'])
def check_user(user_id):
    user_data = request.json
    result = detector.analyze_user(user_id, user_data)
    return jsonify(result)
```

### Example: FastAPI Integration

```python
# In your FastAPI app
from fastapi import FastAPI
from pydantic import BaseModel
from fraud_detector import FraudDetector

app = FastAPI()
detector = FraudDetector()

class UserData(BaseModel):
    id: str
    created_at: str
    activities: list
    recent_contents: list

@app.post("/api/analyze")
async def analyze_user(user_data: UserData):
    result = detector.analyze_user(user_data.id, user_data.dict())
    return result
```

## 🧪 Testing

Run the test suite:

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/

# With coverage
pytest --cov=fraud_detector tests/
```

## 📝 Data Format Reference

### User Data Structure

```python
user_data = {
    'id': 'user_123',
    'created_at': '2024-01-15T10:00:00',  # ISO format
    'email_verified': True,
    'phone_verified': False,
    'profile': {
        'display_name': 'John Doe',
        'bio': 'Software developer',
        'avatar_url': 'https://...',
    },
    'activities': [
        {
            'timestamp': '2024-03-31T14:30:00',
            'action': 'post_content',  # Action type
        },
        # More activities...
    ],
    'recent_contents': [
        {
            'text': 'Great post!',
            'likes_count': 5,
            'shares_count': 2,
            'comments_count': 1,
            'views_count': 50,
        },
        # More content...
    ],
    'login_history': [
        {
            'timestamp': '2024-03-31T14:30:00',
            'successful': True,
            'location': 'New York',
            'device_id': 'device_abc123',
        },
        # More logins...
    ],
    'password_changes': [
        '2024-03-20T10:00:00',
        '2024-03-15T10:00:00',
    ],
}
```

## 🔐 Security Considerations

- **Input Validation** - All inputs are validated before processing
- **No External Calls** - Works entirely offline; no external API dependencies
- **No Data Persistence** - Analysis data is not stored by default
- **Configurable Thresholds** - Adapt to your platform's risk tolerance
- **Audit Logging** - Log analysis results for compliance

## 📄 License

This project is licensed under the GNU General Public License v3.0 (GPL-3.0).

See [LICENSE](LICENSE) file for details.

### Summary

✅ **You are allowed to:**
- Use the package for personal or commercial projects
- Modify the source code for your own use
- Distribute modified or original source code **provided** you license it under GPL-3.0
- Study and learn from the source code

❌ **You are NOT allowed to:**
- Re-license the package under a different license
- Distribute as part of proprietary/commercial closed-source software without making source code public
- Sub-license or sell the software under a restrictive license

## 🤝 Contributing

To contribute, please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 🐛 Issues & Support

Found a bug or have a feature request? Please open an issue on [GitHub Issues](https://github.com/your-org/fraud-detector/issues).

## 📚 Documentation

For detailed documentation, see:
- [Architecture Guide](docs/ARCHITECTURE.md)
- [Configuration Reference](docs/CONFIG.md)
- [Integration Examples](docs/EXAMPLES.md)

---

**Made with ❤️ for community moderation platforms**
