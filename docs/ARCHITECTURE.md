# Fraud Detector Architecture

## Overview

Fraud Detector is a modular, extensible fraud detection library designed to analyze multiple dimensions of user behavior and activity to identify potential fraudulent accounts and activities.

## System Design

```
┌─────────────────────────────────────────┐
│        FraudDetector (Orchestrator)     │
└──────────┬──────────────────────────────┘
           │
           ├──────────────────┬──────────────────┬──────────────────┐
           │                  │                  │                  │
    ┌──────▼──────┐    ┌──────▼──────┐    ┌──────▼──────┐    ┌──────▼──────┐
    │  Behavior   │    │  Account    │    │  Content    │    │ Validators  │
    │  Analysis   │    │  Anomaly    │    │  Patterns   │    │             │
    │  Service    │    │  Service    │    │  Service    │    └─────────────┘
    └─────────────┘    └─────────────┘    └─────────────┘
```

## Core Components

### 1. **FraudDetector** (Main Orchestrator)
- **File**: `src/fraud_detector/fraud_detector.py`
- **Purpose**: Orchestrates all fraud detection services
- **Key Methods**:
  - `analyze_user()` - Comprehensive user-level fraud analysis
  - `analyze_activity()` - Activity-level anomaly detection
  - `batch_analyze()` - Process multiple users
  - `get_risk_summary()` - Generate statistics from results

**Flow**:
1. Validate input data
2. Run parallel analyses across three services
3. Calculate weighted fraud score
4. Determine risk level
5. Generate actionable recommendations

### 2. **BehaviorAnalysisService**
- **File**: `src/fraud_detector/services/behavior_analysis.py`
- **Purpose**: Detects anomalies in user activity patterns
- **Analysis Dimensions**:
  - **Activity Frequency**: Detects unusual spike or drop in activity
  - **Temporal Patterns**: Identifies impossible timing patterns
  - **Velocity**: Detects sudden acceleration in activity rate
  - **Consistency**: Analyzes pattern stability over time

**Scoring Logic**:
```
Low-risk: Normal activity patterns, 1-50 actions/24h
Medium-risk: Elevated frequency, 51-100 actions/24h
High-risk: Suspicious frequency, >100 actions/24h
```

### 3. **AccountAnomalyService**
- **File**: `src/fraud_detector/services/account_anomaly.py`
- **Purpose**: Identifies suspicious account characteristics
- **Analysis Dimensions**:
  - **Account Age**: Penalizes very new accounts
  - **Credential Changes**: Detects rapid password changes, failed logins
  - **Location Changes**: Identifies impossible geographic patterns
  - **Device Changes**: Flags accounts with many different access devices
  - **Profile Completeness**: Penalizes incomplete or generic profiles

**Scoring Logic**:
```
Account age scoring:
- < 1 day: 0.8 (highly suspicious)
- 1-7 days: 0.6 (suspicious)
- 1-4 weeks: 0.3 (elevated risk)
- > 1 month: 0.0 (normal)
```

### 4. **ContentPatternService**
- **File**: `src/fraud_detector/services/content_pattern.py`
- **Purpose**: Analyzes fraud signals in user-generated content
- **Analysis Dimensions**:
  - **Content Diversity**: Detects repetitive/copy-paste content
  - **Spam Patterns**: Identifies URL spam, hashtag spam, mentions
  - **Engagement Patterns**: Detects fake engagement (unusual liking/sharing ratios)
  - **Text Quality**: Analyzes excessive caps, special chars, generic text

**Scoring Logic**:
```
Spam detection:
- >30% identical consecutive content: 0.7
- URL ratio: excessive links = 0.2
- Hashtag spam (>5): 0.15
- Mention spam (>10): 0.15
```

### 5. **Config**
- **File**: `src/fraud_detector/config.py`
- **Purpose**: Centralized configuration management
- **Features**:
  - Environment variable support
  - Singleton pattern for global config
  - Customizable thresholds

**Environment Variables**:
```
FRAUD_DETECTOR_THRESHOLD (default: 0.5)
FRAUD_DETECTOR_HIGH_RISK (default: 0.8)
FRAUD_DETECTOR_CACHE_TTL (default: 3600)
FRAUD_DETECTOR_HISTORY_DAYS (default: 90)
FRAUD_DETECTOR_ML_ENABLED (default: false)
```

### 6. **Validators**
- **File**: `src/fraud_detector/helpers/validators.py`
- **Purpose**: Input validation
- **Validations**:
  - User ID format
  - User data structure
  - Activity data structure
  - Timestamp format (ISO 8601)

## Scoring System

### Fraud Score Calculation

```python
fraud_score = (behavior * 0.40) + (account * 0.35) + (content * 0.25)
```

### Risk Levels

| Score | Level | Color | Action |
|-------|-------|-------|--------|
| 0.00-0.33 | Low | Green | Normal monitoring |
| 0.33-0.66 | Medium | Yellow | Enhanced monitoring |
| 0.66-0.80 | High | Orange | Flag for review |
| 0.80-1.00 | Critical | Red | Immediate action |

### Recommendations Algorithm

```
if score >= 0.80:
    - "Flag for immediate manual review"
    - "Consider temporary account suspension"
    - "Review recent activities and related accounts"

elif score >= 0.66:
    - "Increase monitoring and logging"
    - "Require additional verification"
    - "Review account history"

elif score >= 0.33:
    - "Add to watch list"
    - "Monitor for escalation"
```

## Data Flow Example

### Input
```python
user_data = {
    'id': 'user_123',
    'created_at': '2024-01-15T10:00:00',
    'activities': [...],
    'recent_contents': [...],
    'login_history': [...]
}
```

### Processing
```
1. Validate input ✓
2. Run BehaviorAnalysisService → score: 0.15
3. Run AccountAnomalyService → score: 0.20
4. Run ContentPatternService → score: 0.14
5. Calculate: (0.15*0.40) + (0.20*0.35) + (0.14*0.25) = 0.165
6. Determine risk: "low"
7. Generate recommendations: []
```

### Output
```python
{
    'user_id': 'user_123',
    'fraud_score': 0.165,
    'risk_level': 'low',
    'is_flagged': False,
    'is_high_risk': False,
    'scores': {
        'behavior': 0.15,
        'account': 0.20,
        'content': 0.14
    },
    'recommendations': []
}
```

## Extension Points

### Adding a New Detection Service

1. Create new service class in `src/fraud_detector/services/`
2. Implement `analyze(user_id, user_data) -> float` method
3. Register in `FraudDetector.__init__()`
4. Update score calculation weights

Example:
```python
class SocialNetworkAnomalyService:
    def analyze(self, user_id: str, user_data: Dict[str, Any]) -> float:
        # Custom logic
        return score
```

### Custom Scoring

Override `_calculate_fraud_score()` in `FraudDetector`:
```python
def _calculate_fraud_score(self, behavior, account, content):
    # Custom weighting
    return behavior * 0.5 + account * 0.3 + content * 0.2
```

## Performance Considerations

- **No External APIs**: All analysis is local; no external calls
- **Stateless Design**: Services don't maintain state between calls
- **Linear Time Complexity**: O(n) for most analyses where n = activity count
- **Memory Efficient**: Processes activity history in configurable windows
- **Batch Friendly**: Optimized for analyzing multiple users

## Testing Strategy

- Unit tests for each service
- Integration tests for orchestrator
- Edge case testing (new accounts, no activities, etc.)
- Regression tests for scoring changes

Run tests:
```bash
pytest tests/ -v --cov=src/fraud_detector
```

## Future Enhancements

1. **Machine Learning Integration** (experimental flag: `enable_ml_analysis`)
2. **Custom Model Training** on historical data
3. **Relationship Analysis** (detecting coordinated fraud)
4. **Temporal Prediction** (predicting future fraud patterns)
5. **Cache Layer** for repeated analyses
6. **Event Streaming** integration for real-time analysis
