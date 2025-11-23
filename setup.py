"""
Setup configuration for Splunk SOAR REST API Client
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the contents of README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

setup(
    name="splunk-soar-rest",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Comprehensive Python REST API client for Splunk SOAR with AI-powered diagnostics",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/splunk_soar_rest",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Systems Administration",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.31.0",
        "python-dotenv>=1.0.0",
        "urllib3>=2.0.0",
    ],
    extras_require={
        "web": [
            "flask>=3.0.0",
            "flask-cors>=4.0.0",
        ],
        "ai": [
            "openai>=1.0.0",
            "anthropic>=0.18.0",
            "google-generativeai>=0.3.0",
        ],
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
        ],
        "docs": [
            "sphinx>=7.0.0",
            "sphinx-rtd-theme>=1.3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "soar-diagnostics=web_server:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="splunk soar phantom rest api security automation orchestration",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/splunk_soar_rest/issues",
        "Source": "https://github.com/yourusername/splunk_soar_rest",
        "Documentation": "https://github.com/yourusername/splunk_soar_rest#readme",
    },
)
