# Alphalens Factor Analysis Framework

[![Python](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-green.svg)](https://github.com/your-username/alphalens-factor-analysis/graphs/commit-activity)

A comprehensive, production-ready framework for quantitative factor analysis based on the proven Alphalens methodology developed by Quantopian. This implementation provides both standalone functionality and compatibility with the original Alphalens library.

## 🚀 Quick Start

```python
from alphalens_factor_analysis_workflow import FactorAnalysisWorkflow

# Initialize
workflow = FactorAnalysisWorkflow(
    start_date='2022-01-01',
    end_date='2023-12-31'
)

# Load data and create factor
workflow.load_price_data()
factor = workflow.create_momentum_factor()

# Analyze
factor_data = workflow.prepare_factor_data(factor)
results = workflow.analyze_factor_performance()

# Report
workflow.generate_report()
workflow.plot_analysis_results()
```

## ✨ Key Features

- 🎯 **Complete Factor Analysis Pipeline** - From data loading to comprehensive reporting
- 📊 **Built-in Factor Types** - Momentum, mean reversion, volatility, and custom factors
- 🔍 **Professional Analytics** - IC analysis, quantile returns, turnover, and decay analysis
- 📈 **Advanced Visualization** - Multi-panel dashboards and performance plots
- 🔧 **Flexible Architecture** - Works with or without Alphalens installation
- 📚 **Comprehensive Examples** - 5 detailed factor analysis scenarios
- 🛠️ **Production Ready** - Error handling, data validation, and testing

## 📦 Installation

### Option 1: Automated Setup (Recommended)
```bash
python setup_alphalens_environment.py
```

### Option 2: Manual Installation
```bash
pip install pandas numpy scipy matplotlib seaborn yfinance empyrical statsmodels scikit-learn jupyter

# Optional: Install Alphalens for full compatibility
pip install alphalens-reloaded pyfolio-reloaded
```

### Option 3: Using Requirements File
```bash
pip install -r requirements.txt
```

## 🎓 Examples

### Example 1: Momentum Factor
```python
# Run momentum factor analysis
python factor_analysis_examples.py 1
```

### Example 2: Mean Reversion Factor  
```python
# Run mean reversion analysis
python factor_analysis_examples.py 2
```

### Example 3: Low Volatility Factor
```python
# Run volatility factor analysis  
python factor_analysis_examples.py 3
```

### Example 4: Custom RSI Factor
```python
# Run custom technical factor analysis
python factor_analysis_examples.py 4
```

### Example 5: Multi-Factor Comparison
```python
# Compare multiple factors
python factor_analysis_examples.py 5
```

### Run All Examples
```python
python factor_analysis_examples.py
```

## 📊 Factor Types Supported

### 1. Momentum Factors
Analyze price trend persistence over various lookback periods.
```python
momentum_factor = workflow.create_momentum_factor(
    lookback_period=252,  # 12-month lookback
    skip_days=21         # Avoid short-term reversal
)
```

### 2. Mean Reversion Factors  
Identify stocks deviating from their moving averages.
```python
reversion_factor = workflow.create_mean_reversion_factor(
    short_window=5,   # 1-week average
    long_window=20    # 1-month average
)
```

### 3. Volatility Factors
Low-volatility anomaly and risk-based strategies.
```python
vol_factor = workflow.create_volatility_factor(
    window=20,      # 20-day rolling volatility
    inverse=True    # Low-volatility strategy
)
```

### 4. Custom Factors
Flexible framework for any factor calculation.
```python
# Your custom factor logic
custom_factor = calculate_your_factor(prices)

# Analyze with the same pipeline
factor_data = workflow.prepare_factor_data(custom_factor)
```

## 🔬 Analysis Features

### Information Coefficient (IC) Analysis
- **Spearman Rank Correlation** between factor values and future returns
- **Daily IC Time Series** for consistency assessment  
- **IC Statistics** including mean, standard deviation, and Information Ratio
- **Decay Analysis** to identify optimal holding periods

### Returns Analysis
- **Quantile-Based Analysis** with equal-sized buckets for noise reduction
- **Long-Short Portfolio** simulation for market-neutral strategies
- **Top-Minus-Bottom Spreads** to measure factor strength
- **Risk-Adjusted Metrics** including Sharpe ratios and volatility

### Advanced Analytics
- **Factor Turnover** analysis for transaction cost estimation
- **Sector/Group Analysis** when classification data is available
- **Multi-Period Analysis** across different time horizons
- **Custom Binning** support for discrete factors

## 📋 Interpretation Guide

### Information Coefficient (IC)
- **IC > 0.10**: Excellent predictive power (rare)
- **IC 0.05-0.10**: Good predictive power (target range)
- **IC 0.02-0.05**: Moderate predictive power (acceptable)
- **IC < 0.02**: Weak predictive power (not recommended)

### Information Ratio (IR)
- **IR > 1.0**: Excellent consistency (institutional quality)
- **IR 0.5-1.0**: Good consistency (hedge fund quality)  
- **IR 0.2-0.5**: Moderate consistency (requires diversification)
- **IR < 0.2**: Poor consistency (high risk)

## 🏗️ Project Structure

```
alphalens-factor-analysis/
├── alphalens_factor_analysis_workflow.py  # Main framework class
├── factor_analysis_examples.py            # Practical examples
├── setup_alphalens_environment.py         # Environment setup
├── requirements.txt                       # Package dependencies
├── README.md                              # This file
├── LICENSE                                # MIT license
├── .gitignore                            # Git ignore rules
└── examples/                             # Additional examples
    ├── notebooks/                        # Jupyter notebooks
    └── data/                            # Sample data files
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Development Setup
```bash
# Clone the repository
git clone https://github.com/your-username/alphalens-factor-analysis.git
cd alphalens-factor-analysis

# Install in development mode
pip install -e .

# Run tests
python -m pytest tests/
```

## 📚 Documentation

- [**User Guide**](docs/user_guide.md) - Comprehensive usage documentation
- [**API Reference**](docs/api_reference.md) - Detailed class and method documentation  
- [**Examples Gallery**](docs/examples/) - Additional factor analysis examples
- [**Best Practices**](docs/best_practices.md) - Factor research guidelines

## 🔬 Research Applications

This framework has been used for research in:
- **Equity Factor Investing** - Long-short equity strategies
- **Portfolio Construction** - Risk factor analysis and allocation
- **Alternative Data** - Novel signal evaluation and validation
- **Academic Research** - Factor model validation and testing

## 📖 Citation

If you use this framework in your research, please cite:

```bibtex
@software{alphalens_factor_analysis,
  title={Alphalens Factor Analysis Framework},
  author={Your Name},
  year={2024},
  url={https://github.com/your-username/alphalens-factor-analysis}
}
```

## 🙏 Acknowledgments

- **Quantopian Team** - Original Alphalens methodology and implementation
- **Academic Research** - Factor investing and performance attribution literature  
- **Open Source Community** - Supporting libraries and tools

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This software is for research and educational purposes only. Past performance does not guarantee future results. Always conduct thorough testing and validation before using any factors in live trading.

---

## 📞 Support

- 📧 **Issues**: [GitHub Issues](https://github.com/your-username/alphalens-factor-analysis/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/your-username/alphalens-factor-analysis/discussions)  
- 📚 **Documentation**: [Project Wiki](https://github.com/your-username/alphalens-factor-analysis/wiki)

---

⭐ **Star this repository if you find it helpful!**