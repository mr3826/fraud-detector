# Configuration Reference

## Environment Variables

All configuration can be controlled via environment variables:

### FRAUD_DETECTOR_THRESHOLD
- **Type**: Float (0.0 - 1.0)
- **Default**: 0.5
- **Description**: The minimum fraud score to flag a user as suspicious
- **Example**: `export FRAUD_DETECTOR_THRESHOLD=0.6`

### FRAUD_DETECTOR_HIGH_RISK
- **Type**: Float (0.0 - 1.0)
- **Default**: 0.8
- **Description**: The minimum score to classify as high-risk (triggers urgent actions)
- **Example**: `export FRAUD_DETECTOR_HIGH_RISK=0.75`

### FRAUD_DETECTOR_CACHE_TTL
- **Type**: Integer (seconds)
- **Default**: 3600
- **Description**: Time-to-live for cached analysis results
- **Example**: `export FRAUD_DETECTOR_CACHE_TTL=7200`

### FRAUD_DETECTOR_HISTORY_DAYS
- **Type**: Integer
- **Default**: 90
- **Description**: Maximum days of history to analyze
- **Example**: `export FRAUD_DETECTOR_HISTORY_DAYS=60`

### FRAUD_DETECTOR_ML_ENABLED
- **Type**: Boolean (`true` or `false`)
- **Default**: false
- **Description**: Enable experimental machine learning features
- **Example**: `export FRAUD_DETECTOR_ML_ENABLED=true`

## Programmatic Configuration

```python
from fraud_detector import Config, FraudDetector

# Create custom config
config = Config({
    'base_score_threshold': 0.6,
    'high_risk_threshold': 0.85,
    'cache_ttl_seconds': 7200,
    'max_history_days': 60,
    'enable_ml_analysis': False,
})

# Access values
threshold = config.get('base_score_threshold')  # 0.6

# Update values
config.set('base_score_threshold', 0.55)

# Get all config
all_config = config.to_dict()
```

## Configuration in Django

```python
# settings.py
import os

FRAUD_DETECTOR_CONFIG = {
    'base_score_threshold': float(os.getenv('FRAUD_DETECTOR_THRESHOLD', 0.5)),
    'high_risk_threshold': float(os.getenv('FRAUD_DETECTOR_HIGH_RISK', 0.8)),
}

# In your view
from fraud_detector import FraudDetector, Config

config = Config(FRAUD_DETECTOR_CONFIG)
detector = FraudDetector()
```

## Configuration in Flask

```python
# app.py
import os
from flask import Flask
from fraud_detector import FraudDetector

app = Flask(__name__)

app.config['FRAUD_DETECTOR'] = {
    'base_score_threshold': float(os.getenv('FRAUD_DETECTOR_THRESHOLD', 0.5)),
    'high_risk_threshold': float(os.getenv('FRAUD_DETECTOR_HIGH_RISK', 0.8)),
}

detector = FraudDetector()

@app.route('/api/analyze/<user_id>', methods=['POST'])
def analyze_user(user_id):
    user_data = request.json
    result = detector.analyze_user(user_id, user_data)
    return jsonify(result)
```

## Configuration in FastAPI

```python
# main.py
import os
from fastapi import FastAPI
from fraud_detector import FraudDetector, Config

app = FastAPI()

config = Config({
    'base_score_threshold': float(os.getenv('FRAUD_DETECTOR_THRESHOLD', 0.5)),
    'high_risk_threshold': float(os.getenv('FRAUD_DETECTOR_HIGH_RISK', 0.8)),
})

detector = FraudDetector()

@app.post("/analyze/{user_id}")
async def analyze_user(user_id: str, user_data: dict):
    result = detector.analyze_user(user_id, user_data)
    return result
```

## .env File Example

Create a `.env` file in your project root:

```bash
# Fraud detection thresholds
FRAUD_DETECTOR_THRESHOLD=0.5
FRAUD_DETECTOR_HIGH_RISK=0.8

# Analysis settings
FRAUD_DETECTOR_CACHE_TTL=3600
FRAUD_DETECTOR_HISTORY_DAYS=90

# Features
FRAUD_DETECTOR_ML_ENABLED=false
```

Load with `python-dotenv`:

```python
from dotenv import load_dotenv
import os

load_dotenv()

threshold = float(os.getenv('FRAUD_DETECTOR_THRESHOLD', 0.5))
```

## Platform-Specific Configuration

### High-Sensitivity Platforms (E-commerce, Finance)
```python
Config({
    'base_score_threshold': 0.4,      # Flag earlier
    'high_risk_threshold': 0.7,        # Lower threshold for action
    'max_history_days': 180,           # Longer history
})
```

### Community Platforms (Forums, Social)
```python
Config({
    'base_score_threshold': 0.6,       # Higher tolerance
    'high_risk_threshold': 0.85,       # Only flag serious cases
    'max_history_days': 60,            # Shorter history window
})
```

### Gaming Platforms
```python
Config({
    'base_score_threshold': 0.5,
    'high_risk_threshold': 0.8,
    'enable_ml_analysis': True,        # Use ML for patterns
})
```

## Monitoring Configuration

Enable logging of all analysis:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('fraud_detector')

# Now detector will log analysis results
detector = FraudDetector()
result = detector.analyze_user('user_123', user_data)
logger.info(f"Analysis result: {result}")
```
