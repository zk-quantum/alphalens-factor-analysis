# Practical Examples of Factor Analysis with Alphalens Workflow
# Demonstrates different factor types and analysis patterns

import sys
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

# Import our workflow
sys.path.append('.')
from alphalens_factor_analysis_workflow import FactorAnalysisWorkflow

def create_sample_data(n_assets=20, n_days=500):
    """
    Create sample financial data for testing when market data is not available.
    """
    print("Creating sample financial data for testing...")
    
    # Generate dates
    end_date = datetime.now()
    start_date = end_date - timedelta(days=n_days)
    dates = pd.date_range(start_date, end_date, freq='D')
    dates = dates[dates.dayofweek < 5]  # Business days only
    
    # Generate asset names
    assets = [f'STOCK_{i:03d}' for i in range(n_assets)]
    
    # Generate correlated price series
    np.random.seed(42)  # For reproducibility
    
    # Start with random walk prices
    returns = np.random.normal(0.0005, 0.02, size=(len(dates), n_assets))  # ~0.13% daily return, 2% volatility
    
    # Add some cross-sectional and time-series structure
    # Market factor
    market_returns = np.random.normal(0.0003, 0.015, len(dates))
    market_betas = np.random.uniform(0.5, 1.5, n_assets)
    
    for i in range(n_assets):
        returns[:, i] += market_betas[i] * market_returns
    
    # Add momentum effect (past winners keep winning short-term)
    for t in range(20, len(dates)):
        past_performance = np.mean(returns[t-20:t], axis=0)
        momentum_effect = 0.1 * past_performance  # 10% momentum
        returns[t] += momentum_effect
    
    # Add mean reversion effect (long-term reversion)
    for t in range(60, len(dates)):
        long_past_performance = np.mean(returns[t-60:t-20], axis=0)
        reversion_effect = -0.05 * long_past_performance  # 5% reversion
        returns[t] += reversion_effect
    
    # Generate prices from returns
    prices = pd.DataFrame(returns, index=dates, columns=assets)
    prices = (1 + prices).cumprod() * 100  # Start at $100
    
    return prices

def example_1_momentum_factor():
    """
    Example 1: Analyze a momentum factor
    """
    print("\n" + "="*60)
    print("EXAMPLE 1: MOMENTUM FACTOR ANALYSIS")
    print("="*60)
    
    # Create sample data
    sample_prices = create_sample_data(n_assets=30, n_days=600)
    
    # Initialize workflow with sample data
    workflow = FactorAnalysisWorkflow()
    workflow.prices = sample_prices
    workflow.universe = sample_prices.columns.tolist()
    workflow.start_date = sample_prices.index.min()
    workflow.end_date = sample_prices.index.max()
    
    # Create momentum factor
    print("Creating 12-month momentum factor...")
    momentum_factor = workflow.create_momentum_factor(
        lookback_period=250,  # ~12 months
        skip_days=20          # Skip last 20 days to avoid reversal effects
    )
    
    # Prepare factor data
    print("Preparing factor data...")
    factor_data = workflow.prepare_factor_data(
        momentum_factor,
        periods=(1, 5, 10, 20),  # 1D, 1W, 2W, 1M forward returns
        quantiles=5
    )
    
    # Analyze performance
    print("Analyzing factor performance...")
    results = workflow.analyze_factor_performance(long_short=True)
    
    # Generate report
    workflow.generate_report()
    
    return workflow

def example_2_mean_reversion_factor():
    """
    Example 2: Analyze a mean reversion factor
    """
    print("\n" + "="*60)
    print("EXAMPLE 2: MEAN REVERSION FACTOR ANALYSIS")
    print("="*60)
    
    # Create sample data
    sample_prices = create_sample_data(n_assets=25, n_days=400)
    
    # Initialize workflow
    workflow = FactorAnalysisWorkflow()
    workflow.prices = sample_prices
    workflow.universe = sample_prices.columns.tolist()
    workflow.start_date = sample_prices.index.min()
    workflow.end_date = sample_prices.index.max()
    
    # Create mean reversion factor
    print("Creating short-term mean reversion factor...")
    reversion_factor = workflow.create_mean_reversion_factor(
        short_window=5,   # 1 week
        long_window=20    # 1 month
    )
    
    # Prepare factor data
    factor_data = workflow.prepare_factor_data(
        reversion_factor,
        periods=(1, 2, 5),  # Focus on short-term returns for mean reversion
        quantiles=5
    )
    
    # Analyze performance
    results = workflow.analyze_factor_performance(long_short=True)
    
    # Generate report
    workflow.generate_report()
    
    return workflow

def example_3_volatility_factor():
    """
    Example 3: Analyze a low-volatility factor
    """
    print("\n" + "="*60)
    print("EXAMPLE 3: LOW VOLATILITY FACTOR ANALYSIS")
    print("="*60)
    
    # Create sample data with varying volatility
    sample_prices = create_sample_data(n_assets=30, n_days=500)
    
    # Add volatility heterogeneity
    np.random.seed(42)
    vol_multipliers = np.random.uniform(0.5, 2.0, len(sample_prices.columns))
    
    for i, col in enumerate(sample_prices.columns):
        returns = sample_prices[col].pct_change().fillna(0)
        returns *= vol_multipliers[i]
        sample_prices[col] = (1 + returns).cumprod() * sample_prices[col].iloc[0]
    
    # Initialize workflow
    workflow = FactorAnalysisWorkflow()
    workflow.prices = sample_prices
    workflow.universe = sample_prices.columns.tolist()
    workflow.start_date = sample_prices.index.min()
    workflow.end_date = sample_prices.index.max()
    
    # Create low volatility factor
    print("Creating low volatility factor...")
    vol_factor = workflow.create_volatility_factor(
        window=20,     # 20-day rolling volatility
        inverse=True   # Higher scores for lower volatility
    )
    
    # Prepare factor data
    factor_data = workflow.prepare_factor_data(
        vol_factor,
        periods=(5, 10, 20),  # Medium-term returns
        quantiles=5
    )
    
    # Analyze performance
    results = workflow.analyze_factor_performance(long_short=True)
    
    # Generate report
    workflow.generate_report()
    
    return workflow

def example_4_custom_technical_factor():
    """
    Example 4: Create and analyze a custom technical factor (RSI-based)
    """
    print("\n" + "="*60)
    print("EXAMPLE 4: CUSTOM RSI-BASED FACTOR ANALYSIS")
    print("="*60)
    
    def calculate_rsi(prices, window=14):
        """Calculate Relative Strength Index"""
        delta = prices.diff()
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)
        
        avg_gain = gain.rolling(window=window).mean()
        avg_loss = loss.rolling(window=window).mean()
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    # Create sample data
    sample_prices = create_sample_data(n_assets=25, n_days=400)
    
    # Initialize workflow
    workflow = FactorAnalysisWorkflow()
    workflow.prices = sample_prices
    workflow.universe = sample_prices.columns.tolist()
    workflow.start_date = sample_prices.index.min()
    workflow.end_date = sample_prices.index.max()
    
    # Create RSI-based mean reversion factor
    print("Creating RSI-based factor...")
    rsi_data = calculate_rsi(sample_prices, window=14)
    
    # Convert RSI to mean reversion signal (high RSI = overbought = short signal)
    rsi_factor = -(rsi_data - 50)  # Negative of RSI deviation from neutral (50)
    
    # Convert to factor format
    rsi_factor_data = rsi_factor.stack().to_frame('factor')
    rsi_factor_data.index.names = ['date', 'asset']
    rsi_factor_data = rsi_factor_data.dropna()
    
    # Prepare factor data using custom bins for RSI levels
    factor_data = workflow.prepare_factor_data(
        rsi_factor_data,
        periods=(1, 3, 5),
        quantiles=None,
        bins=[-50, -20, -10, 0, 10, 20, 50]  # Custom bins for RSI levels
    )
    
    # Analyze performance
    results = workflow.analyze_factor_performance(long_short=True)
    
    # Generate report
    workflow.generate_report()
    
    return workflow

def example_5_factor_comparison():
    """
    Example 5: Compare multiple factors side by side
    """
    print("\n" + "="*60)
    print("EXAMPLE 5: MULTIPLE FACTOR COMPARISON")
    print("="*60)
    
    # Create sample data
    sample_prices = create_sample_data(n_assets=35, n_days=600)
    
    # Initialize workflow
    workflow = FactorAnalysisWorkflow()
    workflow.prices = sample_prices
    workflow.universe = sample_prices.columns.tolist()
    workflow.start_date = sample_prices.index.min()
    workflow.end_date = sample_prices.index.max()
    
    # Create multiple factors
    print("Creating multiple factors for comparison...")
    
    # 1. Momentum factor
    momentum_factor = workflow.create_momentum_factor(lookback_period=200, skip_days=20)
    
    # 2. Mean reversion factor  
    reversion_factor = workflow.create_mean_reversion_factor(short_window=5, long_window=20)
    
    # 3. Volatility factor
    vol_factor = workflow.create_volatility_factor(window=20, inverse=True)
    
    # Analyze each factor
    factors = {
        'Momentum': momentum_factor,
        'Mean_Reversion': reversion_factor,
        'Low_Volatility': vol_factor
    }
    
    comparison_results = {}
    
    for factor_name, factor_data in factors.items():
        print(f"\nAnalyzing {factor_name} factor...")
        
        # Create new workflow instance for each factor
        factor_workflow = FactorAnalysisWorkflow()
        factor_workflow.prices = sample_prices
        factor_workflow.universe = sample_prices.columns.tolist()
        factor_workflow.start_date = sample_prices.index.min()
        factor_workflow.end_date = sample_prices.index.max()
        
        # Prepare and analyze
        prepared_data = factor_workflow.prepare_factor_data(
            factor_data,
            periods=(1, 5, 10),
            quantiles=5
        )
        
        results = factor_workflow.analyze_factor_performance(long_short=True)
        comparison_results[factor_name] = {
            'workflow': factor_workflow,
            'results': results
        }
    
    # Create comparison summary
    print("\n" + "="*40)
    print("FACTOR COMPARISON SUMMARY")
    print("="*40)
    
    comparison_summary = []
    
    for factor_name, data in comparison_results.items():
        results = data['results']
        
        if 'ic_analysis' in results and 'ic_stats' in results['ic_analysis']:
            ic_stats = results['ic_analysis']['ic_stats']
            
            if '1D' in ic_stats.index:
                ic_1d = ic_stats.loc['1D', 'mean']
                ir_1d = ic_stats.loc['1D', 'ir']
            else:
                ic_1d = ir_1d = np.nan
            
            if '5D' in ic_stats.index:
                ic_5d = ic_stats.loc['5D', 'mean']
                ir_5d = ic_stats.loc['5D', 'ir']
            else:
                ic_5d = ir_5d = np.nan
        else:
            ic_1d = ir_1d = ic_5d = ir_5d = np.nan
        
        # Get top-minus-bottom returns if available
        tmb_return = np.nan
        tmb_sharpe = np.nan
        
        if ('returns_analysis' in results and 
            'summary_stats' in results['returns_analysis'] and
            '1D' in results['returns_analysis']['summary_stats']):
            
            stats_1d = results['returns_analysis']['summary_stats']['1D']
            if 'top_minus_bottom' in stats_1d:
                tmb_stats = stats_1d['top_minus_bottom']
                tmb_return = tmb_stats['mean'] * 252 * 100  # Annualized %
                tmb_sharpe = tmb_stats['sharpe']
        
        comparison_summary.append({
            'Factor': factor_name,
            'IC_1D': ic_1d,
            'IR_1D': ir_1d,
            'IC_5D': ic_5d,
            'IR_5D': ir_5d,
            'TMB_Return_%': tmb_return,
            'TMB_Sharpe': tmb_sharpe
        })
    
    # Display comparison
    comparison_df = pd.DataFrame(comparison_summary).set_index('Factor')
    print(comparison_df.round(3).to_string())
    
    # Ranking
    print(f"\nRANKING BY 1D INFORMATION RATIO:")
    ranking = comparison_df.sort_values('IR_1D', ascending=False, na_position='last')
    for i, (factor, row) in enumerate(ranking.iterrows(), 1):
        print(f"  {i}. {factor}: IR = {row['IR_1D']:.3f}")
    
    return comparison_results

def run_all_examples():
    """
    Run all factor analysis examples
    """
    print("Running all factor analysis examples...")
    
    examples = [
        ("Momentum Factor", example_1_momentum_factor),
        ("Mean Reversion Factor", example_2_mean_reversion_factor),
        ("Low Volatility Factor", example_3_volatility_factor),
        ("Custom RSI Factor", example_4_custom_technical_factor),
        ("Factor Comparison", example_5_factor_comparison)
    ]
    
    results = {}
    
    for name, example_func in examples:
        try:
            print(f"\n{'='*60}")
            print(f"Running: {name}")
            print('='*60)
            
            result = example_func()
            results[name] = result
            
            print(f"✓ {name} completed successfully")
            
        except Exception as e:
            print(f"✗ {name} failed with error: {e}")
            results[name] = None
    
    # Summary
    print(f"\n{'='*60}")
    print("EXECUTION SUMMARY")
    print('='*60)
    
    successful = sum(1 for r in results.values() if r is not None)
    total = len(results)
    
    print(f"Successful examples: {successful}/{total}")
    
    for name, result in results.items():
        status = "✓ SUCCESS" if result is not None else "✗ FAILED"
        print(f"  {name}: {status}")
    
    return results

if __name__ == "__main__":
    # Run individual example or all examples
    import sys
    
    if len(sys.argv) > 1:
        example_num = sys.argv[1]
        
        examples = {
            '1': example_1_momentum_factor,
            '2': example_2_mean_reversion_factor,
            '3': example_3_volatility_factor,
            '4': example_4_custom_technical_factor,
            '5': example_5_factor_comparison
        }
        
        if example_num in examples:
            examples[example_num]()
        else:
            print(f"Unknown example number: {example_num}")
            print("Available examples: 1, 2, 3, 4, 5")
    else:
        # Run all examples
        results = run_all_examples()