"""Setup configuration for fraud-detector package."""

from setuptools import setup, find_packages

setup(
    name="fraud-detector",
    version="1.0.0",
    description="A flexible fraud detection library for detecting user behavior anomalies",
    author="Your Organization",
    author_email="your-email@example.com",
    url="https://github.com/your-org/fraud-detector",
    license="GPL-3.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    zip_safe=False,
)
