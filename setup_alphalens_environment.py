# Setup Script for Alphalens Factor Analysis Environment
# Installs dependencies and prepares the environment for quantitative factor analysis

import subprocess
import sys
import os
import importlib
import warnings

def install_package(package, import_name=None):
    """
    Install a package using pip and verify installation.
    
    Parameters:
    -----------
    package : str
        Package name for pip install
    import_name : str, optional
        Name to use for import test (if different from package name)
    """
    if import_name is None:
        import_name = package.split('==')[0].replace('-', '_')
    
    print(f"Installing {package}...")
    
    try:
        # Try importing first
        importlib.import_module(import_name)
        print(f"✓ {package} already installed")
        return True
        
    except ImportError:
        # Install if not available
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            
            # Verify installation
            importlib.import_module(import_name)
            print(f"✓ {package} installed successfully")
            return True
            
        except (subprocess.CalledProcessError, ImportError) as e:
            print(f"✗ Failed to install {package}: {e}")
            return False

def setup_alphalens_environment():
    """
    Set up the complete Alphalens factor analysis environment.
    """
    print("="*60)
    print("ALPHALENS FACTOR ANALYSIS ENVIRONMENT SETUP")
    print("="*60)
    
    # Core packages required for the workflow
    required_packages = [
        # Data manipulation and analysis
        ("pandas>=1.3.0", "pandas"),
        ("numpy>=1.19.0", "numpy"),
        ("scipy>=1.7.0", "scipy"),
        
        # Statistical analysis
        ("statsmodels>=0.12.0", "statsmodels"),
        ("scikit-learn>=0.24.0", "sklearn"),
        
        # Visualization
        ("matplotlib>=3.3.0", "matplotlib"),
        ("seaborn>=0.11.0", "seaborn"),
        ("plotly>=5.0.0", "plotly"),
        
        # Financial data
        ("yfinance>=0.1.70", "yfinance"),
        ("pandas-datareader>=0.9.0", "pandas_datareader"),
        
        # Performance and risk analysis
        ("empyrical>=0.5.0", "empyrical"),
        
        # Jupyter for interactive analysis
        ("jupyter>=1.0.0", "jupyter"),
        ("ipython>=7.0.0", "IPython"),
        
        # Additional utilities
        ("tqdm>=4.50.0", "tqdm"),
        ("requests>=2.25.0", "requests")
    ]
    
    # Optional packages (Alphalens and related)
    optional_packages = [
        # Original Alphalens (may not work with newer pandas)
        ("alphalens-reloaded>=0.4.0", "alphalens"),
        
        # Portfolio analysis
        ("pyfolio-reloaded>=0.9.0", "pyfolio"),
        
        # Additional financial libraries
        ("QuantLib-Python>=1.26", "QuantLib"),
        ("zipline-reloaded>=2.2.0", "zipline")
    ]
    
    print("\n1. Installing core packages...")
    print("-" * 40)
    
    failed_core = []
    for package, import_name in required_packages:
        success = install_package(package, import_name)
        if not success:
            failed_core.append(package)
    
    print(f"\nCore packages: {len(required_packages) - len(failed_core)}/{len(required_packages)} installed")
    
    print("\n2. Installing optional packages...")
    print("-" * 40)
    
    failed_optional = []
    for package, import_name in optional_packages:
        success = install_package(package, import_name)
        if not success:
            failed_optional.append(package)
    
    print(f"Optional packages: {len(optional_packages) - len(failed_optional)}/{len(optional_packages)} installed")
    
    # Test the environment
    print("\n3. Testing environment...")
    print("-" * 30)
    
    test_imports = [
        ("pandas", "pd"),
        ("numpy", "np"),
        ("matplotlib.pyplot", "plt"),
        ("scipy.stats", "stats"),
        ("yfinance", "yf"),
        ("empyrical", "ep")
    ]
    
    test_results = {}
    for module, alias in test_imports:
        try:
            exec(f"import {module} as {alias}")
            test_results[module] = True
            print(f"✓ {module}")
        except ImportError as e:
            test_results[module] = False
            print(f"✗ {module}: {e}")
    
    # Test Alphalens specifically
    try:
        import alphalens as al
        alphalens_available = True
        print("✓ alphalens (full functionality)")
    except ImportError:
        alphalens_available = False
        print("⚠ alphalens (using manual implementation)")
    
    # Create test script
    print("\n4. Creating test scripts...")
    print("-" * 30)
    
    test_script = """
# Test Script for Alphalens Environment
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import yfinance as yf
from datetime import datetime, timedelta

def test_basic_functionality():
    print("Testing basic functionality...")
    
    # Test data download
    try:
        data = yf.download(['AAPL', 'MSFT'], 
                          start='2023-01-01', 
                          end='2023-02-01', 
                          progress=False)
        print("✓ Data download works")
        
        # Test basic analysis
        returns = data['Adj Close'].pct_change().dropna()
        print(f"✓ Return calculation works: {returns.shape}")
        
        # Test plotting
        plt.figure(figsize=(10, 6))
        data['Adj Close'].plot()
        plt.title('Stock Prices Test')
        plt.savefig('test_plot.png', dpi=100, bbox_inches='tight')
        plt.close()
        print("✓ Plotting works (saved test_plot.png)")
        
        return True
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        return False

if __name__ == "__main__":
    test_basic_functionality()
"""
    
    with open("test_environment.py", "w") as f:
        f.write(test_script)
    
    print("✓ Created test_environment.py")
    
    # Create requirements file
    requirements_content = """
# Alphalens Factor Analysis Environment Requirements
# Core packages
pandas>=1.3.0
numpy>=1.19.0
scipy>=1.7.0
matplotlib>=3.3.0
seaborn>=0.11.0
statsmodels>=0.12.0
scikit-learn>=0.24.0
yfinance>=0.1.70
empyrical>=0.5.0
jupyter>=1.0.0
ipython>=7.0.0
tqdm>=4.50.0

# Optional packages
alphalens-reloaded>=0.4.0
pyfolio-reloaded>=0.9.0
plotly>=5.0.0
pandas-datareader>=0.9.0
"""
    
    with open("requirements.txt", "w") as f:
        f.write(requirements_content)
    
    print("✓ Created requirements.txt")
    
    # Create README
    readme_content = """
# Alphalens Factor Analysis Environment

This environment provides a complete setup for quantitative factor analysis using Alphalens patterns and methodologies.

## Files Included

1. `alphalens_factor_analysis_workflow.py` - Main workflow class
2. `factor_analysis_examples.py` - Practical examples
3. `test_environment.py` - Environment test script
4. `requirements.txt` - Package requirements
5. `setup_alphalens_environment.py` - This setup script

## Quick Start

1. **Test Environment**:
   ```python
   python test_environment.py
   ```

2. **Run Examples**:
   ```python
   # Run all examples
   python factor_analysis_examples.py
   
   # Run specific example
   python factor_analysis_examples.py 1  # Momentum factor
   python factor_analysis_examples.py 2  # Mean reversion
   python factor_analysis_examples.py 3  # Low volatility
   python factor_analysis_examples.py 4  # Custom RSI
   python factor_analysis_examples.py 5  # Factor comparison
   ```

3. **Custom Analysis**:
   ```python
   from alphalens_factor_analysis_workflow import FactorAnalysisWorkflow
   
   # Initialize
   workflow = FactorAnalysisWorkflow(
       start_date='2022-01-01',
       end_date='2023-12-31'
   )
   
   # Load data
   workflow.load_price_data()
   
   # Create factor
   factor = workflow.create_momentum_factor()
   
   # Analyze
   factor_data = workflow.prepare_factor_data(factor)
   results = workflow.analyze_factor_performance()
   
   # Report
   workflow.generate_report()
   workflow.plot_analysis_results()
   ```

## Factor Types Supported

1. **Momentum Factor** - Based on past price performance
2. **Mean Reversion Factor** - Based on deviation from moving averages
3. **Volatility Factor** - Based on price volatility patterns
4. **Custom Factors** - User-defined factor calculations

## Analysis Features

- Information Coefficient (IC) analysis
- Quantile-based returns analysis
- Factor decay analysis
- Turnover analysis
- Risk-adjusted performance metrics
- Comprehensive reporting and visualization

## Key Concepts

### Information Coefficient (IC)
- Spearman rank correlation between factor values and future returns
- Values between 0.05-0.1 indicate moderate predictive power
- Values >0.1 indicate strong predictive power

### Information Ratio (IR)
- IC mean divided by IC standard deviation
- Measures consistency of factor performance
- Values >0.5 are considered good, >1.0 excellent

### Quantile Analysis
- Divides universe into equal-sized buckets based on factor values
- Analyzes return patterns across quantiles
- Top-minus-bottom spread measures factor strength

## Troubleshooting

### Common Issues

1. **Alphalens Installation**:
   ```bash
   pip install alphalens-reloaded
   ```

2. **Data Issues**:
   - Use manual factor preparation if Alphalens unavailable
   - Check date ranges and asset coverage
   - Ensure sufficient data for analysis periods

3. **Memory Issues**:
   - Reduce universe size for testing
   - Use shorter time periods
   - Process data in batches

### Environment Test

Run the environment test to verify setup:
```python
python test_environment.py
```

This will test data download, calculations, and plotting capabilities.
"""
    
    with open("README.md", "w") as f:
        f.write(readme_content)
    
    print("✓ Created README.md")
    
    # Final summary
    print("\n" + "="*60)
    print("SETUP COMPLETE")
    print("="*60)
    
    total_core = len(required_packages)
    successful_core = total_core - len(failed_core)
    
    total_optional = len(optional_packages)
    successful_optional = total_optional - len(failed_optional)
    
    print(f"Core packages: {successful_core}/{total_core} installed")
    print(f"Optional packages: {successful_optional}/{total_optional} installed")
    
    if failed_core:
        print(f"\nFailed core packages:")
        for package in failed_core:
            print(f"  - {package}")
    
    if failed_optional:
        print(f"\nFailed optional packages:")
        for package in failed_optional:
            print(f"  - {package}")
    
    print(f"\nAlphalens available: {'Yes' if alphalens_available else 'No (using manual implementation)'}")
    
    print("\nNext steps:")
    print("1. Run 'python test_environment.py' to test the setup")
    print("2. Run 'python factor_analysis_examples.py' to see examples")
    print("3. Check README.md for detailed usage instructions")
    
    # Return setup status
    setup_status = {
        'core_packages_success': successful_core / total_core,
        'optional_packages_success': successful_optional / total_optional,
        'alphalens_available': alphalens_available,
        'failed_core': failed_core,
        'failed_optional': failed_optional,
        'total_success': (successful_core + successful_optional) / (total_core + total_optional)
    }
    
    return setup_status

def quick_test():
    """
    Quick test of the environment after setup.
    """
    print("\nRunning quick environment test...")
    
    try:
        # Test imports
        import pandas as pd
        import numpy as np
        import matplotlib.pyplot as plt
        
        # Test basic functionality
        data = pd.DataFrame(np.random.randn(100, 2), columns=['A', 'B'])
        data.cumsum().plot()
        plt.title('Quick Test Plot')
        plt.savefig('quick_test.png', dpi=100)
        plt.close()
        
        print("✓ Quick test passed")
        return True
        
    except Exception as e:
        print(f"✗ Quick test failed: {e}")
        return False

if __name__ == "__main__":
    # Run the setup
    setup_status = setup_alphalens_environment()
    
    # Run quick test
    if setup_status['total_success'] > 0.8:  # If >80% packages installed successfully
        quick_test()
    else:
        print("\nSkipping quick test due to installation issues")
        print("Please resolve package installation problems first")