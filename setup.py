"""Setup configuration for Alphalens Factor Analysis Framework."""

from setuptools import setup, find_packages
import os

# Read the contents of README file
this_directory = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

# Read requirements
with open(os.path.join(this_directory, 'requirements.txt'), encoding='utf-8') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="alphalens-factor-analysis",
    version="1.0.0",
    author="Alphalens Factor Analysis Team",
    author_email="",
    description="A comprehensive framework for quantitative factor analysis based on Alphalens methodology",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/alphalens-factor-analysis",
    packages=find_packages(),
    py_modules=[
        "alphalens_factor_analysis_workflow",
        "factor_analysis_examples",
        "setup_alphalens_environment"
    ],
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Financial and Insurance Industry",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "Topic :: Office/Business :: Financial :: Investment",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    extras_require={
        "full": [
            "alphalens-reloaded>=0.4.0",
            "pyfolio-reloaded>=0.9.0",
            "plotly>=5.0.0",
        ],
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.10.0",
            "black>=21.0.0",
            "isort>=5.0.0",
            "flake8>=3.8.0",
            "mypy>=0.800",
        ],
    },
    entry_points={
        "console_scripts": [
            "alphalens-setup=setup_alphalens_environment:setup_alphalens_environment",
            "alphalens-examples=factor_analysis_examples:run_all_examples",
        ],
    },
    keywords="quantitative finance, factor analysis, alphalens, investment research, portfolio analysis",
    project_urls={
        "Bug Reports": "https://github.com/your-username/alphalens-factor-analysis/issues",
        "Source": "https://github.com/your-username/alphalens-factor-analysis",
        "Documentation": "https://github.com/your-username/alphalens-factor-analysis/wiki",
    },
    include_package_data=True,
    zip_safe=False,
)