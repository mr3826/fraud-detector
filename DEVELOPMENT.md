# Development Quick Reference

## Project Structure

```
fraud-detector/
├── src/
│   └── fraud_detector/              # Main package
│       ├── __init__.py              # Package exports
│       ├── config.py                # Configuration management
│       ├── fraud_detector.py        # Main orchestrator
│       ├── services/                # Detection services
│       │   ├── __init__.py
│       │   ├── behavior_analysis.py # Activity pattern analysis
│       │   ├── account_anomaly.py   # Account characteristics
│       │   └── content_pattern.py   # Content-based detection
│       └── helpers/                 # Utilities
│           ├── __init__.py
│           └── validators.py        # Input validation
├── tests/                           # Test suite
│       ├── __init__.py
│       ├── test_fraud_detector.py   # Unit tests
│       └── test_integration.py      # Integration tests
├── docs/                            # Documentation
│       ├── ARCHITECTURE.md          # System design
│       └── CONFIG.md                # Configuration reference
├── examples.py                      # Usage examples
├── pyproject.toml                   # Modern Python packaging
├── setup.py                         # Traditional packaging
├── README.md                        # User documentation
├── CONTRIBUTING.md                  # Developer guide
├── SECURITY.md                      # Security policy
├── EASY_MODERATOR_INTEGRATION.md   # Integration guide
├── GET_STARTED_GITHUB.md           # GitHub setup
├── requirements-dev.txt             # Dev dependencies
├── .gitignore                       # Git exclusions
├── LICENSE                          # GPL-3.0 license
└── .github/
    └── workflows/
        └── tests.yml                # GitHub Actions CI/CD
```

## Development Workflow

### 1. Clone & Setup

```bash
git clone https://github.com/YOUR_ORG/fraud-detector.git
cd fraud-detector
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -e ".[dev]"
```

### 2. Make Changes

Edit files in `src/fraud_detector/`:
- Core: `fraud_detector.py`
- Services: `services/*.py`
- Helpers: `helpers/*.py`

### 3. Test Locally

```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_fraud_detector.py::test_validators -v

# Run with coverage
pytest tests/ --cov=fraud_detector --cov-report=html
```

### 4. Format & Lint

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Check type hints
mypy src/

# Lint
flake8 src/ tests/
```

### 5. Commit & Push

```bash
git add src/
git commit -m "feat: add new feature description"
git push origin feature-branch
```

## Testing Strategy

### Unit Tests
Location: `tests/test_fraud_detector.py`

Test individual components:
```python
def test_validators_email():
    """Test email validation"""
    assert is_valid_email("test@example.com") == True
    assert is_valid_email("invalid") == False
```

### Integration Tests
Location: `tests/test_integration.py`

Test component interactions:
```python
def test_full_fraud_analysis_flow():
    """Test complete fraud detection flow"""
    detector = FraudDetector()
    result = detector.analyze_user("user_123", user_data)
    assert result["fraud_score"] in [0.0, 1.0]
```

### Running Tests

```bash
# All tests
pytest tests/

# Verbose output
pytest tests/ -v

# With coverage report
pytest tests/ --cov=fraud_detector

# Watch mode (auto-rerun on file change)
pytest tests/ --watch
```

## Code Style Guidelines

### Python Version
- Target: Python 3.8+
- Type hints required
- Docstring format: Google style

### Naming Conventions
- Classes: `PascalCase` (e.g., `FraudDetector`)
- Functions/methods: `snake_case` (e.g., `analyze_user`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `DEFAULT_THRESHOLD`)
- Private: Leading underscore (e.g., `_internal_method`)

### Docstring Template

```python
def analyze_user(self, user_id: str, user_data: dict) -> dict:
    """Analyze user for fraud indicators.
    
    Args:
        user_id: Unique user identifier
        user_data: Dictionary containing user profile information
                  including 'account_age', 'profile', 'activity'
        
    Returns:
        Dictionary with fraud analysis results:
        {
            'fraud_score': float (0.0-1.0),
            'risk_level': str ('low', 'medium', 'high', 'critical'),
            'is_flagged': bool,
            'recommendations': [str]
        }
        
    Raises:
        ValueError: If user_data is invalid
        TypeError: If user_id is not a string
    """
```

### Error Handling

```python
# Good
try:
    result = analyze_activity(data)
except ValueError as e:
    logger.error(f"Invalid data: {e}")
    raise

# Avoid
try:
    result = analyze_activity(data)
except:  # Never catch bare exceptions
    pass
```

## Common Tasks

### Adding a New Detection Service

1. Create `src/fraud_detector/services/new_service.py`:
```python
class NewAnalysisService:
    def analyze(self, data: dict) -> float:
        """Analyze data and return fraud score (0.0-1.0)"""
        pass
```

2. Import in `fraud_detector.py`:
```python
from .services.new_service import NewAnalysisService
```

3. Add to orchestrator:
```python
self.new_service = NewAnalysisService()
# In _calculate_fraud_score():
new_score = self.new_service.analyze(data)
```

4. Update weight in config:
```python
SCORING_WEIGHTS = {
    'behavior': 0.35,      # reduced from 0.40
    'account': 0.30,       # reduced from 0.35
    'content': 0.20,       # reduced from 0.25
    'new_analysis': 0.15,  # new service
}
```

5. Add tests in `tests/`:
```python
def test_new_analysis_service():
    service = NewAnalysisService()
    assert service.analyze(test_data) >= 0.0
    assert service.analyze(test_data) <= 1.0
```

### Updating Configuration

1. Add to `config.py`:
```python
DEFAULTS = {
    'new_setting': 'value',
}
self.new_setting = os.getenv('FRAUD_DETECTOR_NEW_SETTING', DEFAULTS['new_setting'])
```

2. Update `docs/CONFIG.md`
3. Update `README.md` Configuration section
4. Add tests for new config

### Adding Documentation

1. Create file in `docs/` or update `README.md`
2. Use Markdown format with proper heading hierarchy
3. Include code examples
4. Link from main `README.md`

## Release Process

### Version Numbering (Semantic Versioning)
- `MAJOR.MINOR.PATCH` (e.g., `1.0.0`)
- `1.0.0` → `1.0.1` (patch fix)
- `1.0.0` → `1.1.0` (new feature)
- `1.0.0` → `2.0.0` (breaking change)

### Steps to Release

1. Update version in `pyproject.toml`:
```toml
[project]
version = "1.0.1"
```

2. Update version in `src/fraud_detector/__init__.py`:
```python
__version__ = "1.0.1"
```

3. Update `CHANGELOG.md` with changes

4. Commit and tag:
```bash
git add pyproject.toml src/fraud_detector/__init__.py CHANGELOG.md
git commit -m "Release v1.0.1"
git tag v1.0.1
git push origin main --tags
```

5. Create GitHub Release for tag (auto-publishes to PyPI)

## Debugging

### Enable Debug Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('fraud_detector')
```

### Common Issues

| Issue | Solution |
|-------|----------|
| Import errors | Install with `pip install -e .` |
| Test failures | Ensure Python 3.8+, run `pytest tests/ -v` |
| Type errors | Run `mypy src/` to check type hints |
| Format issues | Run `black src/` to reformat |

## Performance Tips

### Batch Processing
```python
# Good - process multiple users
results = detector.batch_analyze(users_list)

# Avoid - individual calls in loop
for user in users_list:
    result = detector.analyze_user(user['id'], user)
```

### Caching
Config includes `cache_ttl_seconds`:
```python
config.set('cache_ttl_seconds', 3600)  # Cache for 1 hour
```

### Database Queries (when integrated)
```python
# Use select_related() and prefetch_related() with Django ORM
User.objects.select_related('profile').all()
```

## Useful Commands

```bash
# Create virtual environment
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Format code
black src/ tests/

# Check types
mypy src/

# Lint
flake8 src/ tests/

# Build distribution
python -m build

# Upload to PyPI (requires credentials)
twine upload dist/*
```

## Resources

- **Python**: https://python.org/docs
- **Pytest**: https://docs.pytest.org/
- **GitHub**: https://docs.github.com/
- **PyPI**: https://pypi.org/help/
- **Type Hints**: https://peps.python.org/pep-0484/

## Related Documentation

- [README.md](README.md) - User guide
- [ARCHITECTURE.md](docs/ARCHITECTURE.md) - System design
- [CONFIG.md](docs/CONFIG.md) - Configuration
- [CONTRIBUTING.md](CONTRIBUTING.md) - Contribution guidelines
- [SECURITY.md](SECURITY.md) - Security policy
- [EASY_MODERATOR_INTEGRATION.md](EASY_MODERATOR_INTEGRATION.md) - Integration guide
- [GET_STARTED_GITHUB.md](GET_STARTED_GITHUB.md) - GitHub setup

---

Happy coding! 🚀
