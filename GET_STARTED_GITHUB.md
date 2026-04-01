# Fraud Detector - Getting Started for GitHub

This guide will help you publish the Fraud Detector package to GitHub and eventually to PyPI.

## 1. Initialize GitHub Repository

```bash
cd fraud-detector
git init
git add .
git commit -m "Initial commit: Fraud Detector package"
```

## 2. Create GitHub Repository

1. Go to https://github.com/new
2. Name: `fraud-detector`
3. Description: "A flexible fraud detection library for detecting user behavior anomalies"
4. Choose Public (for open source)
5. Click "Create repository"

## 3. Push to GitHub

```bash
git remote add origin https://github.com/YOUR_ORG/fraud-detector.git
git branch -M main
git push -u origin main
```

## 4. Update Configuration Files

Update these files with your actual information:

### pyproject.toml
```toml
[project]
authors = [
    {name = "Your Name", email = "your-email@example.com"}
]

[project.urls]
Repository = "https://github.com/YOUR_ORG/fraud-detector"
```

### README.md
Replace:
- `your-org` → Your GitHub organization
- `your-email@example.com` → Your email

### setup.py
```python
setup(
    author="Your Name",
    author_email="your-email@example.com",
    url="https://github.com/YOUR_ORG/fraud-detector",
)
```

## 5. Add GitHub Topics

In GitHub repo Settings → About section, add topics:
- `fraud-detection`
- `anomaly-detection`
- `user-behavior`
- `content-moderation`
- `security`
- `python`

## 6. Enable GitHub Features

### Branch Protection Rules
Settings → Branches → Add rule for `main`:
- ✅ Require pull request reviews
- ✅ Require status checks to pass
- ✅ Require branches to be up to date

### Require status checks
- ✅ Tests & Coverage workflow

## 7. Publish to PyPI (Optional)

### Step A: Create pypi.org account
1. Go to https://pypi.org/account/register/
2. Create account and enable 2FA

### Step B: Create API token
1. Go to https://pypi.org/manage/account/tokens/
2. "Add API token"
3. Scope: "Entire account"
4. Copy token

### Step C: Add to GitHub Secrets
1. GitHub Settings → Secrets and variables → Actions
2. New repository secret:
   - Name: `PYPI_API_TOKEN`
   - Value: (paste token from Step B)

### Step D: Create publish workflow
Create `.github/workflows/publish.yml`:

```yaml
name: Publish to PyPI

on:
  release:
    types: [created]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: 3.11
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install build twine
    
    - name: Build distribution
      run: python -m build
    
    - name: Publish to PyPI
      uses: pypa/gh-action-pypi-publish@release/v1
      with:
        password: ${{ secrets.PYPI_API_TOKEN }}
```

### Step E: Create a release
1. Go to GitHub Releases
2. Draft new release
3. Tag: `v1.0.0`
4. Title: `Fraud Detector 1.0.0`
5. Publish release
6. GitHub Actions will automatically publish to PyPI!

## 8. Verify Installation

After publishing to PyPI (or install from GitHub):

```bash
pip install fraud-detector
```

or

```bash
pip install git+https://github.com/YOUR_ORG/fraud-detector.git@main
```

## 9. Create Documentation Site (Optional)

Using GitHub Pages:

1. Settings → Pages
2. Source: "Deploy from a branch"
3. Branch: `main`
4. Folder: `/docs`

Then create `docs/index.md`:

```markdown
# Fraud Detector

[Documentation](architecture.md) | [PyPI](https://pypi.org/project/fraud-detector) | [GitHub](https://github.com/YOUR_ORG/fraud-detector)

A flexible fraud detection library...
```

## 10. Add Badges to README

Add to README.md:

```markdown
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![PyPI](https://img.shields.io/pypi/v/fraud-detector.svg)](https://pypi.org/project/fraud-detector/)
[![GitHub](https://img.shields.io/badge/github-fraud--detector-blue)](https://github.com/YOUR_ORG/fraud-detector)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL%203.0-blue.svg)](LICENSE)
[![Tests](https://github.com/YOUR_ORG/fraud-detector/actions/workflows/tests.yml/badge.svg)](https://github.com/YOUR_ORG/fraud-detector/actions)
```

## Versioning Strategy

Follow [Semantic Versioning](https://semver.org/):

- `MAJOR.MINOR.PATCH` (e.g., `1.0.0`)
- `MAJOR`: Breaking changes
- `MINOR`: New features (backwards compatible)
- `PATCH`: Bug fixes

## Release Checklist

Before each release:

- [ ] Update `__version__` in `src/fraud_detector/__init__.py`
- [ ] Update version in `pyproject.toml`
- [ ] Update `CHANGELOG.md` with changes
- [ ] Run all tests: `pytest tests/ -v`
- [ ] Ensure tests pass
- [ ] Commit: `git commit -m "Release v1.0.X"`
- [ ] Tag: `git tag v1.0.X`
- [ ] Push: `git push origin main --tags`
- [ ] Create GitHub Release from tag
- [ ] Package auto-publishes to PyPI

## Version Bump Commands

```bash
# For testing, use dev versions
1.0.0.dev0

# Patch release (bug fix)
1.0.1

# Minor release (new feature)
1.1.0

# Major release (breaking change)
2.0.0
```

## Maintenance

### Regular Updates
- Monthly: Check for Python version updates
- Quarterly: Review and update dependencies (if added)
- Quarterly: Analyze security advisories

### Monitoring
- Watch GitHub Issues
- Monitor PyPI download stats
- Track GitHub stars/forks

## Contributing Guide

See [CONTRIBUTING.md](../CONTRIBUTING.md) for:
- Code style
- Testing requirements
- PR process
- Development setup

## Support

- GitHub Issues: Report bugs and request features
- GitHub Discussions: Ask questions
- Email: your-email@example.com

---

**Ready to go!** Push to GitHub and start collaborating.
