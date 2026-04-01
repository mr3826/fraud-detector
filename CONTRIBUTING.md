# Contributing to Fraud Detector

First off, thanks for considering contributing to Fraud Detector! It's people like you that make this package such a great tool.

## Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code.

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check the issue list as you might find out that you don't need to create one. When you are creating a bug report, please include as many details as possible:

* **Use a clear and descriptive title**
* **Describe the exact steps which reproduce the problem**
* **Provide specific examples to demonstrate the steps**
* **Describe the behavior you observed after following the steps**
* **Explain which behavior you expected to see instead and why**
* **Include screenshots if possible**
* **Include your Python version and environment details**

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, please include:

* **Use a clear and descriptive title**
* **Provide a step-by-step description of the suggested enhancement**
* **Provide specific examples to demonstrate the steps**
* **Describe the current behavior and the expected behavior**
* **Explain why this enhancement would be useful**

### Pull Requests

* Fill in the required template
* Follow the Python styleguides
* Include appropriate test cases
* Update documentation as needed
* End all files with a newline

## Styleguides

### Git Commit Messages

* Use the present tense ("Add feature" not "Added feature")
* Use the imperative mood ("Move cursor to..." not "Moves cursor to...")
* Limit the first line to 72 characters or less
* Reference issues and pull requests liberally after the first line

### Python Styleguide

* Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
* Use [Black](https://github.com/psf/black) for code formatting
* Use [flake8](https://flake8.pycqa.org/) for linting
* Use type hints for all functions
* Write docstrings for all modules, classes, and functions

Example:

```python
def calculate_fraud_score(behavior: float, account: float, content: float) -> float:
    """
    Calculate weighted fraud score.
    
    Args:
        behavior: Behavior anomaly score (0.0 - 1.0)
        account: Account anomaly score (0.0 - 1.0)
        content: Content fraud score (0.0 - 1.0)
    
    Returns:
        Weighted fraud score (0.0 - 1.0)
    """
    return (behavior * 0.4) + (account * 0.35) + (content * 0.25)
```

### Documentation Styleguide

* Use Markdown for documentation
* Include code examples where applicable
* Keep documentation up-to-date with code changes

## Development Setup

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/your-username/fraud-detector.git
   cd fraud-detector
   ```

3. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. Install in development mode:
   ```bash
   pip install -e ".[dev]"
   ```

5. Run tests:
   ```bash
   pytest tests/ -v
   ```

6. Create your feature branch:
   ```bash
   git checkout -b feature/amazing-feature
   ```

7. Make your changes and commit:
   ```bash
   git commit -m 'Add amazing feature'
   ```

8. Push to the branch:
   ```bash
   git push origin feature/amazing-feature
   ```

9. Open a Pull Request on GitHub

## Testing

All code should have tests. We use `pytest` for testing:

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src/fraud_detector

# Run a specific test file
pytest tests/test_fraud_detector.py

# Run a specific test
pytest tests/test_fraud_detector.py::TestFraudDetector::test_analyze_normal_user
```

## License

By contributing to this project, you agree that your contributions will be licensed under its GPL-3.0 License.
