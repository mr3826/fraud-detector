# Local Testing & Validation Guide

This guide helps you verify the Fraud Detector package works correctly before publishing to GitHub and PyPI.

## Pre-Flight Checklist

### 1. Python Environment Setup

```bash
cd fraud-detector
python --version  # Ensure 3.8+
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install --upgrade pip setuptools wheel
```

### 2. Install Development Dependencies

```bash
pip install -e ".[dev]"
```

This installs:
- Package in editable mode (auto-reloads code changes)
- `pytest` - Testing framework
- `black` - Code formatter
- `flake8` - Linter
- `mypy` - Type checker
- `isort` - Import sorter

### 3. Verify Installation

```bash
python -c "from fraud_detector import FraudDetector; print('✓ Import successful')"
```

Expected output:
```
✓ Import successful
```

## Code Quality Checks

### 1. Run Tests

```bash
# Run all tests
pytest tests/ -v

# Output should show:
# tests/test_fraud_detector.py::test_validators_user_id PASSED
# tests/test_fraud_detector.py::test_validators_timestamp PASSED
# ...
# ======================== X passed in Y.XXs ========================
```

### 2. Test Coverage Report

```bash
pytest tests/ --cov=fraud_detector --cov-report=html --cov-report=term

# View HTML report
# Windows: start htmlcov\index.html
# Mac: open htmlcov/index.html
# Linux: xdg-open htmlcov/index.html
```

Target coverage: **>80%** for core modules

### 3. Format & Fix Code Style

```bash
# Check code formatting
black src/ tests/ --check

# Auto-fix formatting
black src/ tests/

# Sort imports
isort src/ tests/

# Check linting issues
flake8 src/ tests/

# Check type hints
mypy src/ --ignore-missing-imports
```

## Functional Testing

### 1. Quick Import Test

```bash
python -c "
from fraud_detector import FraudDetector, Config
print('✓ Core imports work')
"
```

### 2. Basic Analysis Test

```bash
python examples.py
```

Expected output:
```
Example 1: Basic Fraud Analysis
================================
User ID: user_123
Fraud Score: 0.15
Risk Level: low
Is Flagged: False
Recommendations: ['Continue monitoring']
```

### 3. Configuration Test

```bash
python -c "
from fraud_detector import Config, get_config, set_config
config = get_config()
print(f'✓ Default threshold: {config.fraud_score_threshold}')
set_config(Config(fraud_score_threshold=0.6))
updated = get_config()
print(f'✓ Updated threshold: {updated.fraud_score_threshold}')
"
```

Expected output:
```
✓ Default threshold: 0.5
✓ Updated threshold: 0.6
```

### 4. Integration Test

```bash
python -m pytest tests/test_integration.py -v
```

Expected output:
```
tests/test_integration.py::test_full_fraud_analysis_flow PASSED
tests/test_integration.py::test_batch_analysis_consistency PASSED
tests/test_integration.py::test_risk_summary_calculation PASSED
======================== 3 passed in X.XXs ========================
```

## Platform Testing

### Test on Multiple Python Versions

If available locally:

```bash
# Python 3.8
python3.8 -m venv venv38
source venv38/bin/activate
pip install -e ".[dev]"
pytest tests/

# Python 3.9
python3.9 -m venv venv39
source venv39/bin/activate
pip install -e ".[dev]"
pytest tests/

# Python 3.10+
python3.10 -m venv venv310
source venv310/bin/activate
pip install -e ".[dev]"
pytest tests/
```

Alternatively, GitHub Actions will test all versions after push.

### Test on Different OS

| OS | Command |
|----|---------|
| **Windows (PowerShell)** | `py -3.10 -m venv venv && venv\Scripts\activate && pip install -e ".[dev]" && pytest` |
| **macOS** | `python3 -m venv venv && source venv/bin/activate && pip install -e ".[dev]" && pytest` |
| **Linux** | `python3 -m venv venv && source venv/bin/activate && pip install -e ".[dev]" && pytest` |

## Package Distribution Testing

### 1. Build Package Locally

```bash
pip install build
python -m build
```

Expected output:
```
Successfully built fraud_detector-1.0.0-py3-none-any.whl
```

Files created:
- `dist/fraud_detector-1.0.0-py3-none-any.whl` (wheel)
- `dist/fraud_detector-1.0.0.tar.gz` (source)

### 2. Install from Local Wheel

```bash
pip uninstall fraud-detector -y
pip install dist/fraud_detector-1.0.0-py3-none-any.whl

# Test installation
python -c "from fraud_detector import FraudDetector; print('✓ Wheel install works')"
```

### 3. Install from Local Source Archive

```bash
pip uninstall fraud-detector -y
pip install dist/fraud_detector-1.0.0.tar.gz

# Test installation
python -c "from fraud_detector import FraudDetector; print('✓ Source install works')"
```

### 4. Verify Package Metadata

```bash
pip show fraud-detector
```

Expected output shows:
- Name: fraud-detector
- Version: 1.0.0
- Location: (path to site-packages)
- Requires: (should be empty for core)
- Summary: Description text

## Documentation Verification

### 1. Check README Rendering

```bash
# Install readme tools
pip install twine readme-renderer

# Check README can be rendered
twine check dist/*
```

Expected output:
```
Checking distribution dist/fraud_detector-1.0.0-py3-none-any.whl: Passed
Checking distribution dist/fraud_detector-1.0.0.tar.gz: Passed
```

### 2. Verify All Documentation Files Exist

```bash
# Windows
@(
  'README.md',
  'CONTRIBUTING.md',
  'SECURITY.md',
  'EASY_MODERATOR_INTEGRATION.md',
  'docs/ARCHITECTURE.md',
  'docs/CONFIG.md',
  'GET_STARTED_GITHUB.md',
  'DEVELOPMENT.md'
) | ForEach-Object { if (Test-Path $_) { "✓ $_" } else { "✗ MISSING: $_" } }

# Mac/Linux
for file in README.md CONTRIBUTING.md SECURITY.md EASY_MODERATOR_INTEGRATION.md \
            docs/ARCHITECTURE.md docs/CONFIG.md GET_STARTED_GITHUB.md DEVELOPMENT.md; do
  [ -f "$file" ] && echo "✓ $file" || echo "✗ MISSING: $file"
done
```

### 3. Test All Links in Documentation

```bash
# Install markdownlint
npm install -g markdownlint-cli2

# Check markdown files
markdownlint-cli2 "*.md" "docs/*.md"
```

## Performance Testing

### 1. Benchmark Analysis Speed

```python
import time
from fraud_detector import FraudDetector

detector = FraudDetector()

# Sample data
user_data = {
    'account_age': 30,
    'profile': {'name': 'test', 'bio': 'test'},
    'activity': {'total_actions': 50},
}

# Benchmark
start = time.time()
for _ in range(1000):
    detector.analyze_user('user_123', user_data)
end = time.time()

print(f"1000 analyses in {end - start:.3f}s")
print(f"Average: {(end - start) / 1000 * 1000:.2f}ms per analysis")
```

Expected performance:
- Single analysis: < 5ms
- 1000 analyses: < 5 seconds

### 2. Memory Usage

```python
import tracemalloc
from fraud_detector import FraudDetector

tracemalloc.start()
detector = FraudDetector()
current, peak = tracemalloc.get_traced_memory()
print(f"Memory usage: {peak / 1024 / 1024:.2f} MB")
tracemalloc.stop()
```

Expected: < 100 MB

## Security Checks

### 1. Dependency Audit

```bash
pip install safety
safety check
```

Expected: No vulnerable dependencies

### 2. Type Checking

```bash
mypy src/ --strict --ignore-missing-imports
```

Should show:
- Success: 0 errors
- Or list of issues to fix

### 3. Code Scanning (GitHub)

Will run automatically after push:
- CodeQL scanning
- Dependabot checks
- Workflow validations

## Final Pre-Publish Checklist

- [ ] ✓ Python environment set up (`python --version` shows 3.8+)
- [ ] ✓ All tests pass (`pytest tests/ -v` shows all PASSED)
- [ ] ✓ Code formatted (`black`, `isort` run successfully)
- [ ] ✓ No linting issues (`flake8` shows no errors)
- [ ] ✓ Type checking passes (`mypy` shows no errors)
- [ ] ✓ Package builds (`python -m build` succeeds)
- [ ] ✓ Wheel installs (`pip install dist/*.whl` succeeds)
- [ ] ✓ Examples work (`python examples.py` runs without errors)
- [ ] ✓ README renders (`twine check dist/*` passes)
- [ ] ✓ All docs exist (`README.md`, `docs/`, etc.)
- [ ] ✓ GitHub topics added (fraud-detection, python, etc.)
- [ ] ✓ License file present (`LICENSE` exists)
- [ ] ✓ `.gitignore` configured
- [ ] ✓ CI/CD workflow ready (`.github/workflows/tests.yml`)

## Troubleshooting

### Issue: Import Error

```
ModuleNotFoundError: No module named 'fraud_detector'
```

**Solution:**
```bash
cd fraud-detector
pip install -e .
```

### Issue: Tests Fail

```
FAILED tests/test_fraud_detector.py::test_validators
```

**Solution:**
```bash
# Check Python version
python --version  # Must be 3.8+

# Reinstall dependencies
pip install --upgrade pytest
pip install -e ".[dev]"

# Run with verbose output
pytest tests/test_fraud_detector.py::test_validators -vv
```

### Issue: Black/Isort Format Issues

```
would reformat file.py
```

**Solution:**
```bash
black src/ tests/
isort src/ tests/
```

### Issue: Type Checking Errors

```
error: Incompatible types in assignment
```

**Solution:**
```bash
# Add type hint
result: float = my_function(data)

# Or add type ignore for known issues (use sparingly)
result = my_function(data)  # type: ignore
```

## Next Steps

✅ **All tests passing?** → Push to GitHub using `GET_STARTED_GITHUB.md`

✅ **Ready for PyPI?** → Follow PyPI publication steps in `GET_STARTED_GITHUB.md`

✅ **Need to integrate with Easy Moderator?** → Follow `EASY_MODERATOR_INTEGRATION.md`

---

**Ready to ship!** 🚀
