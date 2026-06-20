"""ATOM_PLATFORM package setup."""

from pathlib import Path
from setuptools import setup, find_packages

long_description = (Path(__file__).parent / "docs" / "architecture.md").read_text(encoding="utf-8")

setup(
    name="atom-platform",
    version="1.0.0",
    description="AI-native semantic architecture intelligence engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="ATOM Platform",
    python_requires=">=3.12",
    packages=find_packages(exclude=["tests*", "demo*"]),
    install_requires=[
        "fastapi>=0.111.0",
        "uvicorn[standard]>=0.29.0",
        "pydantic>=2.7.0",
        "networkx>=3.3",
        "watchdog>=4.0.0",
        "rich>=13.7.0",
        "click>=8.1.7",
        "lxml>=5.2.0",
    ],
    extras_require={
        "dev": [
            "pytest>=8.2.0",
            "pytest-asyncio>=0.23.0",
            "httpx>=0.27.0",
            "ruff>=0.4.0",
            "mypy>=1.10.0",
        ],
        "ai": [
            "sentence-transformers>=2.7.0",
            "numpy>=1.26.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "atom=atom_platform.cli.main:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Application Frameworks",
        "Topic :: Software Development :: Quality Assurance",
    ],
)
