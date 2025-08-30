#!/usr/bin/env python3
"""
Domain Reseller - Advanced AI-Powered Domain Investment Platform
Setup and packaging configuration
"""

from setuptools import setup, find_packages
import os
import re

def get_version():
    """Extract version from __init__.py"""
    try:
        with open('app/__init__.py', 'r') as f:
            content = f.read()
            version_match = re.search(r"__version__ = ['\"]([^'\"]*)['\"]", content)
            if version_match:
                return version_match.group(1)
    except FileNotFoundError:
        pass
    return "3.0.0"  # Default version

def get_long_description():
    """Get long description from README"""
    try:
        with open('README.md', 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return "Advanced AI-powered domain investment platform with ML predictions, competitive analysis, and portfolio optimization."

def get_requirements():
    """Get requirements from requirements.txt"""
    requirements = []
    try:
        with open('requirements.txt', 'r') as f:
            for line in f:
                line = line.strip()
                # Skip comments and empty lines
                if line and not line.startswith('#'):
                    requirements.append(line)
    except FileNotFoundError:
        # Fallback core requirements
        requirements = [
            'Flask>=3.0.3',
            'Flask-SQLAlchemy>=3.1.1',
            'Flask-Migrate>=4.0.7',
            'SQLAlchemy>=2.0.32',
            'python-dotenv>=1.0.1',
            'requests>=2.32.3',
            'beautifulsoup4>=4.12.3',
            'lxml>=5.3.0',
            'tldextract>=5.1.2',
            'pandas>=2.3.1',
            'numpy>=2.3.2',
            'scikit-learn>=1.7.1',
            'selenium>=4.35.0',
            'playwright>=1.55.0',
        ]
    return requirements

setup(
    name="lecheyne-ai",
    version=get_version(),
    description="Advanced AI-Powered Domain Investment Platform by Lecheyne AI",
    long_description=get_long_description(),
    long_description_content_type="text/markdown",
    author="Dayle Lecheyne",
    author_email="sticky.pty.ltd@gmail.com",
    maintainer="Sticky Pty Ltd (ABN: 74 689 285 096)",
    url="https://github.com/stickyptyltd/lecheyne-ai",
    packages=find_packages(),
    include_package_data=True,
    zip_safe=False,
    
    # Requirements
    install_requires=get_requirements(),
    python_requires=">=3.9",
    
    # Optional dependencies
    extras_require={
        'dev': [
            'pytest>=7.0.0',
            'pytest-cov>=4.0.0',
            'black>=23.0.0',
            'flake8>=6.0.0',
            'mypy>=1.0.0',
        ],
        'docs': [
            'sphinx>=5.0.0',
            'sphinx-rtd-theme>=1.0.0',
        ],
        'monitoring': [
            'sentry-sdk>=1.0.0',
            'prometheus-client>=0.15.0',
        ]
    },
    
    # Package data
    package_data={
        'app': [
            'templates/*/*.html',
            'templates/*/*/*.html',
            'static/*.*',
            'static/*/*.*',
            'sitebuilder/*/*.j2',
            'sitebuilder/*/*.*',
        ],
        '': ['*.md', '*.txt', '*.yml', '*.yaml', '*.ini'],
    },
    
    # Entry points
    entry_points={
        'console_scripts': [
            'lecheyne-ai=run:main',
            'lecheyne-ai-migrate=tools.migrate:main',
            'lecheyne-ai-export=tools.export_flippa_pack:main',
        ],
    },
    
    # Classifiers
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Web Environment",
        "Framework :: Flask",
        "Intended Audience :: Financial and Insurance Industry",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Topic :: Internet :: WWW/HTTP :: Dynamic Content",
        "Topic :: Office/Business :: Financial :: Investment",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Application Frameworks",
    ],
    
    # Keywords
    keywords=[
        "domain", "investment", "ai", "ml", "prediction", "valuation", 
        "portfolio", "competitive-analysis", "web-scraping", "flask"
    ],
    
    # Project URLs
    project_urls={
        "Documentation": "https://docs.lecheyne.ai/",
        "Source": "https://github.com/stickyptyltd/lecheyne-ai",
        "Bug Reports": "https://github.com/stickyptyltd/lecheyne-ai/issues",
        "Funding": "https://github.com/sponsors/stickyptyltd",
    },
)