# Easy Moderator Integration Guide

This guide shows how to integrate Fraud Detector into the Easy Moderator application.

## Installation in Easy Moderator

### Step 1: Add to requirements

Add to `easy-moderator/requirements.txt`:

```
fraud-detector @ git+https://github.com/your-org/fraud-detector.git@main
```

Or when published to PyPI:

```
fraud-detector>=1.0.0
```

### Step 2: Configure in settings

Create `easy_moderator/config/fraud_detection.py`:

```python
import os
from fraud_detector import Config

FRAUD_DETECTOR_CONFIG = Config({
    'base_score_threshold': float(os.getenv('FRAUD_DETECTOR_THRESHOLD', 0.5)),
    'high_risk_threshold': float(os.getenv('FRAUD_DETECTOR_HIGH_RISK', 0.8)),
    'max_history_days': 90,
})
```

### Step 3: Create a service layer

Create `easy_moderator/services/fraud_service.py`:

```python
from fraud_detector import FraudDetector
from easy_moderator.models import User, Activity, Post
from easy_moderator.config.fraud_detection import FRAUD_DETECTOR_CONFIG

detector = FraudDetector()

class FraudDetectionService:
    @staticmethod
    def analyze_user_for_fraud(user_id: str):
        """Analyze a user for fraud signals."""
        user = User.objects.get(id=user_id)
        
        # Convert ORM objects to dictionaries
        user_data = {
            'id': user.id,
            'created_at': user.created_at.isoformat(),
            'email_verified': user.email_verified,
            'phone_verified': user.phone_verified,
            'profile': {
                'display_name': user.display_name,
                'bio': user.bio or '',
                'avatar_url': user.avatar_url,
            },
            'activities': [
                {
                    'timestamp': a.created_at.isoformat(),
                    'action': a.action_type,
                }
                for a in user.activities.all()[:100]
            ],
            'recent_contents': [
                {
                    'text': p.content,
                    'likes_count': p.likes.count(),
                    'shares_count': p.shares.count(),
                    'comments_count': p.comments.count(),
                    'views_count': p.views,
                }
                for p in Post.objects.filter(author=user).order_by('-created_at')[:20]
            ],
            'login_history': [
                {
                    'timestamp': l.created_at.isoformat(),
                    'successful': l.success,
                    'location': l.location or 'Unknown',
                    'device_id': l.device_id,
                }
                for l in user.login_events.all()[:20]
            ],
            'password_changes': [
                pc.created_at.isoformat()
                for pc in user.password_change_log.all()[:10]
            ],
        }
        
        return detector.analyze_user(user_id, user_data)
    
    @staticmethod
    def flag_user_if_necessary(user_id: str):
        """Analyze and flag user if fraud detected."""
        result = FraudDetectionService.analyze_user_for_fraud(user_id)
        user = User.objects.get(id=user_id)
        
        if result['is_high_risk']:
            user.fraud_flag = True
            user.fraud_score = result['fraud_score']
            user.fraud_status = 'high_risk'
            user.save()
            
            # Alert moderators
            from easy_moderator.services.alert_service import AlertService
            AlertService.alert_moderators(
                f"High-risk user detected: {user_id}",
                f"Fraud score: {result['fraud_score']:.2%}",
                user
            )
        
        elif result['is_flagged']:
            user.fraud_flag = True
            user.fraud_score = result['fraud_score']
            user.fraud_status = 'flagged'
            user.save()
        
        return result
    
    @staticmethod
    def batch_analyze_all_users():
        """Analyze all users for fraud."""
        from django.db.models import F
        
        users = User.objects.all()
        user_data_list = []
        
        for user in users:
            # Build user data as above
            # ...
            pass
        
        results = detector.batch_analyze(user_data_list)
        summary = detector.get_risk_summary(results)
        
        return {
            'summary': summary,
            'results': results,
        }
```

### Step 4: Create API endpoint

Create `easy_moderator/api/views/fraud_check.py`:

```python
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from easy_moderator.services.fraud_service import FraudDetectionService

@api_view(['POST'])
@permission_classes([IsAdminUser])
def check_user_fraud(request, user_id):
    """Check a single user for fraud."""
    try:
        result = FraudDetectionService.analyze_user_for_fraud(user_id)
        return Response(result, status=status.HTTP_200_OK)
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )

@api_view(['POST'])
@permission_classes([IsAdminUser])
def batch_check_fraud(request):
    """Batch check all users."""
    try:
        result = FraudDetectionService.batch_analyze_all_users()
        return Response(result, status=status.HTTP_200_OK)
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
```

### Step 5: Add to URL routing

In `easy_moderator/api/urls.py`:

```python
from django.urls import path
from easy_moderator.api.views import fraud_check

urlpatterns = [
    # ... other routes ...
    path('api/fraud/check/<user_id>/', fraud_check.check_user_fraud),
    path('api/fraud/batch/', fraud_check.batch_check_fraud),
]
```

### Step 6: Configure signals (optional)

In `easy_moderator/signals.py`:

```python
from django.db.models.signals import post_save
from django.dispatch import receiver
from easy_moderator.models import User
from easy_moderator.services.fraud_service import FraudDetectionService

@receiver(post_save, sender=User)
def check_fraud_on_user_update(sender, instance, created, **kwargs):
    """Check for fraud when user is created or updated."""
    if created:
        # Analyze new users immediately
        FraudDetectionService.flag_user_if_necessary(instance.id)
```

## Environment Configuration

Add to `.env`:

```bash
# Fraud detection settings
FRAUD_DETECTOR_THRESHOLD=0.5
FRAUD_DETECTOR_HIGH_RISK=0.8
FRAUD_DETECTOR_CACHE_TTL=3600
FRAUD_DETECTOR_HISTORY_DAYS=90
```

## Using in Templates/Admin

In `easy_moderator/admin.py`:

```python
from django.contrib import admin
from easy_moderator.models import User

class UserAdmin(admin.ModelAdmin):
    list_display = ['id', 'email', 'fraud_score', 'fraud_status']
    list_filter = ['fraud_status']
    
    def fraud_score(self, obj):
        return f"{obj.fraud_score:.2%}" if obj.fraud_score else "Not analyzed"
    fraud_score.short_description = "Fraud Score"

admin.site.register(User, UserAdmin)
```

## Scheduled Analysis

Using Celery for periodic fraud checks:

```python
# easy_moderator/tasks.py
from celery import shared_task
from easy_moderator.services.fraud_service import FraudDetectionService

@shared_task
def analyze_all_users_daily():
    """Run daily fraud analysis on all users."""
    result = FraudDetectionService.batch_analyze_all_users()
    
    # Log results
    from django.core.mail import send_mail
    send_mail(
        'Daily Fraud Analysis Report',
        f"Flagged: {result['summary']['flagged_count']}\n"
        f"High Risk: {result['summary']['high_risk_count']}",
        'noreply@example.com',
        ['admin@example.com'],
    )

# In settings.py or celery schedule:
CELERY_BEAT_SCHEDULE = {
    'analyze-all-users-daily': {
        'task': 'easy_moderator.tasks.analyze_all_users_daily',
        'schedule': crontab(hour=2, minute=0),  # 2 AM daily
    },
}
```

## Dashboard Integration

Display fraud metrics on moderation dashboard:

```python
# easy_moderator/services/dashboard_service.py
from django.db.models import Avg, Count
from easy_moderator.models import User

def get_fraud_metrics():
    """Get fraud detection metrics."""
    flagged_users = User.objects.filter(fraud_flag=True)
    
    return {
        'total_flagged': flagged_users.count(),
        'high_risk_count': flagged_users.filter(fraud_status='high_risk').count(),
        'average_fraud_score': flagged_users.aggregate(Avg('fraud_score'))['fraud_score__avg'],
        'flagged_percentage': (flagged_users.count() / User.objects.count()) * 100,
    }
```

## Testing

```python
# easy_moderator/tests/test_fraud_detection.py
from django.test import TestCase
from easy_moderator.models import User
from easy_moderator.services.fraud_service import FraudDetectionService

class FraudDetectionTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create(
            email='test@example.com',
            display_name='Test User'
        )
    
    def test_analyze_user(self):
        result = FraudDetectionService.analyze_user_for_fraud(self.user.id)
        self.assertIn('fraud_score', result)
        self.assertIn('risk_level', result)
```

## Troubleshooting

### Import errors
Ensure `fraud_detector` is installed:
```bash
pip install -e path/to/fraud-detector
```

### Missing user data
Verify all user data is properly serialized to dictionaries before passing to detector.

### Performance issues
- Use batch analysis for multiple users
- Set `max_history_days` to limit analyzed history
- Run analyses in background tasks (Celery)

---

For more information, see the main [README.md](../README.md) and [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md).
