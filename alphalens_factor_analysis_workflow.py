# Comprehensive Alphalens Factor Analysis Workflow
# Based on Quantopian/Alphalens implementation patterns

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings
from datetime import datetime, timedelta
import yfinance as yf

# Alphalens imports (when available)
try:
    import alphalens as al
    ALPHALENS_AVAILABLE = True
except ImportError:
    ALPHALENS_AVAILABLE = False
    print("Warning: Alphalens not installed. Install with: pip install alphalens-reloaded")

class FactorAnalysisWorkflow:
    """
    Comprehensive workflow for alpha factor analysis using Alphalens patterns.
    
    This class implements the complete factor analysis pipeline including:
    - Data preparation and validation
    - Factor computation and forward returns calculation
    - Information Coefficient (IC) analysis
    - Returns analysis (quantile-based and factor-weighted)
    - Turnover analysis
    - Sector/group analysis
    - Risk analysis integration
    """
    
    def __init__(self, universe=None, start_date=None, end_date=None, 
                 benchmark='SPY', risk_free_rate=0.02):
        """
        Initialize the factor analysis workflow.
        
        Parameters:
        -----------
        universe : list
            List of asset symbols to analyze
        start_date : str or datetime
            Analysis start date
        end_date : str or datetime  
            Analysis end date
        benchmark : str
            Benchmark symbol for comparison
        risk_free_rate : float
            Annual risk-free rate for Sharpe calculations
        """
        self.universe = universe or self._get_default_universe()
        self.start_date = pd.to_datetime(start_date) if start_date else datetime.now() - timedelta(days=365*2)
        self.end_date = pd.to_datetime(end_date) if end_date else datetime.now()
        self.benchmark = benchmark
        self.risk_free_rate = risk_free_rate
        
        # Data storage
        self.prices = None
        self.factor_data = None
        self.sectors = None
        
        # Analysis results
        self.factor_analysis_results = {}
        
    def _get_default_universe(self):
        """Get a default universe of liquid stocks for analysis."""
        # S&P 500 subset for demonstration
        return ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'JPM', 
                'JNJ', 'V', 'WMT', 'PG', 'UNH', 'DIS', 'HD', 'MA', 'BAC', 'ADBE',
                'CRM', 'NFLX', 'KO', 'PEP', 'TMO', 'ABBV', 'COST', 'AVGO', 'TXN',
                'LIN', 'ACN', 'MDT', 'NKE', 'CVX', 'NEE', 'BMY', 'T', 'QCOM']
    
    def load_price_data(self, period_buffer_days=30):
        """
        Load historical price data for the universe.
        
        Parameters:
        -----------
        period_buffer_days : int
            Extra days to load beyond end_date for forward returns calculation
        """
        print(f"Loading price data for {len(self.universe)} assets...")
        
        # Extend end date for forward returns calculation
        extended_end = self.end_date + timedelta(days=period_buffer_days)
        
        try:
            # Download data
            data = yf.download(
                self.universe,
                start=self.start_date,
                end=extended_end,
                progress=True
            )
            
            # Extract adjusted close prices
            if len(self.universe) > 1:
                self.prices = data['Adj Close'].dropna(axis=1, how='all')
            else:
                self.prices = pd.DataFrame(data['Adj Close'])
                self.prices.columns = self.universe
            
            # Filter out assets with insufficient data
            min_observations = int((self.end_date - self.start_date).days * 0.7)  # 70% coverage
            valid_assets = []
            
            for asset in self.prices.columns:
                valid_data = self.prices[asset].dropna()
                if len(valid_data) >= min_observations:
                    valid_assets.append(asset)
                else:
                    print(f"Excluding {asset}: insufficient data ({len(valid_data)} obs)")
            
            self.prices = self.prices[valid_assets]
            self.universe = valid_assets
            
            print(f"Loaded price data for {len(self.universe)} valid assets")
            print(f"Date range: {self.prices.index.min()} to {self.prices.index.max()}")
            
        except Exception as e:
            print(f"Error loading price data: {e}")
            raise
    
    def compute_forward_returns(self, periods=(1, 5, 10)):
        """
        Compute forward returns for specified periods.
        
        Parameters:
        -----------
        periods : tuple
            Periods (in days) for forward returns calculation
            
        Returns:
        --------
        pd.DataFrame : Forward returns data
        """
        if self.prices is None:
            raise ValueError("Price data not loaded. Call load_price_data() first.")
            
        forward_returns = {}
        
        for period in periods:
            # Calculate forward returns
            fwd_ret = self.prices.pct_change(period).shift(-period)
            forward_returns[f'{period}D'] = fwd_ret
            
        return pd.concat(forward_returns, axis=1)
    
    def create_momentum_factor(self, lookback_period=252, skip_days=21):
        """
        Create a momentum factor based on price trends.
        
        Parameters:
        -----------
        lookback_period : int
            Days to look back for momentum calculation
        skip_days : int
            Days to skip from end to avoid reversal effects
            
        Returns:
        --------
        pd.DataFrame : Factor values indexed by date and asset
        """
        if self.prices is None:
            raise ValueError("Price data not loaded. Call load_price_data() first.")
            
        print(f"Computing momentum factor (lookback={lookback_period}, skip={skip_days})")
        
        # Calculate momentum as total return over period, skipping recent days
        momentum_returns = (
            self.prices.shift(skip_days) / self.prices.shift(lookback_period + skip_days) - 1
        )
        
        # Convert to long format for Alphalens
        factor_data = momentum_returns.stack().to_frame('factor')
        factor_data.index.names = ['date', 'asset']
        
        # Remove NaN values
        factor_data = factor_data.dropna()
        
        print(f"Generated momentum factor for {factor_data.shape[0]} observations")
        
        return factor_data
    
    def create_mean_reversion_factor(self, short_window=5, long_window=20):
        """
        Create a mean reversion factor based on price deviations from moving average.
        
        Parameters:
        -----------
        short_window : int
            Short-term moving average window
        long_window : int
            Long-term moving average window
            
        Returns:
        --------
        pd.DataFrame : Factor values indexed by date and asset
        """
        if self.prices is None:
            raise ValueError("Price data not loaded. Call load_price_data() first.")
            
        print(f"Computing mean reversion factor (short={short_window}, long={long_window})")
        
        # Calculate moving averages
        short_ma = self.prices.rolling(window=short_window).mean()
        long_ma = self.prices.rolling(window=long_window).mean()
        
        # Mean reversion signal: negative when price above long-term average
        mean_reversion = (long_ma - self.prices) / long_ma
        
        # Convert to long format
        factor_data = mean_reversion.stack().to_frame('factor')
        factor_data.index.names = ['date', 'asset']
        factor_data = factor_data.dropna()
        
        print(f"Generated mean reversion factor for {factor_data.shape[0]} observations")
        
        return factor_data
    
    def create_volatility_factor(self, window=20, inverse=True):
        """
        Create a volatility-based factor.
        
        Parameters:
        -----------
        window : int
            Rolling window for volatility calculation
        inverse : bool
            If True, create low-volatility factor (higher scores for lower vol)
            
        Returns:
        --------
        pd.DataFrame : Factor values indexed by date and asset
        """
        if self.prices is None:
            raise ValueError("Price data not loaded. Call load_price_data() first.")
            
        print(f"Computing volatility factor (window={window}, inverse={inverse})")
        
        # Calculate rolling volatility
        returns = self.prices.pct_change()
        volatility = returns.rolling(window=window).std()
        
        # Create factor (inverse volatility for low-vol factor)
        if inverse:
            vol_factor = -volatility  # Negative so low vol gets high scores
        else:
            vol_factor = volatility
            
        # Convert to long format
        factor_data = vol_factor.stack().to_frame('factor')
        factor_data.index.names = ['date', 'asset']
        factor_data = factor_data.dropna()
        
        print(f"Generated volatility factor for {factor_data.shape[0]} observations")
        
        return factor_data
    
    def prepare_factor_data(self, factor_values, periods=(1, 5, 10), quantiles=5, 
                          bins=None, sectors=None):
        """
        Prepare factor data in Alphalens format with forward returns.
        
        Parameters:
        -----------
        factor_values : pd.DataFrame
            Factor values indexed by date and asset
        periods : tuple
            Periods for forward returns calculation
        quantiles : int or list
            Number of quantiles or custom quantile boundaries
        bins : int or list
            Number of bins or custom bin boundaries
        sectors : pd.DataFrame
            Sector classification for assets
            
        Returns:
        --------
        pd.DataFrame : Clean factor data ready for Alphalens analysis
        """
        if not ALPHALENS_AVAILABLE:
            return self._manual_prepare_factor_data(factor_values, periods, quantiles)
        
        print("Preparing factor data with forward returns...")
        
        # Get price data aligned with factor dates
        factor_dates = factor_values.index.get_level_values('date').unique()
        price_data = self.prices.loc[factor_dates[0]:factor_dates[-1] + timedelta(days=max(periods))]
        
        try:
            # Use Alphalens utility function
            factor_data = al.utils.get_clean_factor_and_forward_returns(
                factor=factor_values['factor'],
                prices=price_data,
                quantiles=quantiles,
                bins=bins,
                periods=periods,
                groupby=sectors,
                max_loss=0.35  # Allow up to 35% data loss
            )
            
            print(f"Prepared factor data: {factor_data.shape[0]} observations")
            print(f"Periods: {list(factor_data.columns[:len(periods)])}")
            
            self.factor_data = factor_data
            return factor_data
            
        except Exception as e:
            print(f"Error in factor data preparation: {e}")
            # Fall back to manual preparation
            return self._manual_prepare_factor_data(factor_values, periods, quantiles)
    
    def _manual_prepare_factor_data(self, factor_values, periods, quantiles):
        """Manual factor data preparation when Alphalens is not available."""
        print("Using manual factor data preparation...")
        
        # Calculate forward returns manually
        forward_returns = self.compute_forward_returns(periods)
        
        # Align factor values with forward returns
        aligned_data = []
        
        for date in factor_values.index.get_level_values('date').unique():
            if date not in forward_returns.index:
                continue
                
            day_factors = factor_values.loc[date]
            day_returns = forward_returns.loc[date]
            
            # Find common assets
            common_assets = day_factors.index.intersection(day_returns.index)
            
            if len(common_assets) == 0:
                continue
                
            day_data = pd.DataFrame({
                'factor': day_factors.loc[common_assets, 'factor']
            })
            
            # Add forward returns
            for period in periods:
                col_name = f'{period}D'
                if col_name in day_returns.columns:
                    day_data[col_name] = day_returns.loc[common_assets, col_name]
            
            # Add date and asset to index
            day_data.index = pd.MultiIndex.from_product(
                [[date], day_data.index], names=['date', 'asset']
            )
            
            aligned_data.append(day_data)
        
        if not aligned_data:
            raise ValueError("No aligned data found between factors and returns")
            
        factor_data = pd.concat(aligned_data)
        
        # Calculate quantiles
        factor_data['factor_quantile'] = factor_data.groupby('date')['factor'].transform(
            lambda x: pd.qcut(x.rank(method='first'), quantiles, labels=False) + 1
        )
        
        print(f"Manually prepared factor data: {factor_data.shape[0]} observations")
        
        self.factor_data = factor_data.dropna()
        return self.factor_data
    
    def analyze_factor_performance(self, factor_data=None, long_short=True):
        """
        Comprehensive factor performance analysis.
        
        Parameters:
        -----------
        factor_data : pd.DataFrame
            Prepared factor data (uses self.factor_data if None)
        long_short : bool
            Whether to analyze as long-short portfolio
            
        Returns:
        --------
        dict : Analysis results
        """
        if factor_data is None:
            factor_data = self.factor_data
        
        if factor_data is None:
            raise ValueError("No factor data available. Call prepare_factor_data() first.")
            
        print("Analyzing factor performance...")
        
        results = {}
        
        # 1. Basic Statistics
        results['basic_stats'] = self._calculate_basic_stats(factor_data)
        
        # 2. Information Coefficient Analysis
        results['ic_analysis'] = self._calculate_ic_analysis(factor_data)
        
        # 3. Returns Analysis
        results['returns_analysis'] = self._calculate_returns_analysis(factor_data, long_short)
        
        # 4. Quantile Analysis
        results['quantile_analysis'] = self._calculate_quantile_analysis(factor_data)
        
        # 5. Factor Decay Analysis
        results['decay_analysis'] = self._calculate_factor_decay(factor_data)
        
        self.factor_analysis_results = results
        
        print("Factor analysis completed.")
        return results
    
    def _calculate_basic_stats(self, factor_data):
        """Calculate basic factor statistics."""
        stats = {}
        
        # Factor distribution
        stats['factor_stats'] = factor_data['factor'].describe()
        
        # Quantile statistics
        if 'factor_quantile' in factor_data.columns:
            quantile_stats = factor_data.groupby('factor_quantile')['factor'].agg([
                'count', 'mean', 'std', 'min', 'max'
            ])
            quantile_stats['count_pct'] = quantile_stats['count'] / len(factor_data) * 100
            stats['quantile_stats'] = quantile_stats
        
        # Time coverage
        date_range = factor_data.index.get_level_values('date')
        stats['date_coverage'] = {
            'start_date': date_range.min(),
            'end_date': date_range.max(),
            'total_days': (date_range.max() - date_range.min()).days,
            'trading_days': len(date_range.unique())
        }
        
        # Asset coverage
        assets = factor_data.index.get_level_values('asset')
        stats['asset_coverage'] = {
            'unique_assets': len(assets.unique()),
            'avg_assets_per_day': len(assets) / len(date_range.unique())
        }
        
        return stats
    
    def _calculate_ic_analysis(self, factor_data):
        """Calculate Information Coefficient analysis."""
        ic_results = {}
        
        # Get forward return columns
        return_cols = [col for col in factor_data.columns if col.endswith('D') and col != 'factor']
        
        if not return_cols:
            print("Warning: No forward return columns found for IC analysis")
            return ic_results
        
        # Calculate period-wise IC
        def calculate_ic(group):
            ics = {}
            for col in return_cols:
                if col in group.columns and not group[col].isna().all():
                    # Spearman correlation
                    corr = group['factor'].corr(group[col], method='spearman')
                    ics[col] = corr
            return pd.Series(ics)
        
        # Daily IC
        daily_ic = factor_data.groupby('date').apply(calculate_ic)
        
        ic_results['daily_ic'] = daily_ic
        
        # IC Statistics
        ic_stats = {}
        for col in return_cols:
            if col in daily_ic.columns:
                col_ic = daily_ic[col].dropna()
                ic_stats[col] = {
                    'mean': col_ic.mean(),
                    'std': col_ic.std(),
                    'ir': col_ic.mean() / col_ic.std() if col_ic.std() > 0 else 0,
                    'positive_rate': (col_ic > 0).mean(),
                    'significant_rate': (col_ic.abs() > 0.05).mean()  # Rough significance threshold
                }
        
        ic_results['ic_stats'] = pd.DataFrame(ic_stats).T
        
        return ic_results
    
    def _calculate_returns_analysis(self, factor_data, long_short=True):
        """Calculate returns analysis by quantile."""
        returns_results = {}
        
        if 'factor_quantile' not in factor_data.columns:
            print("Warning: No factor quantiles found for returns analysis")
            return returns_results
        
        # Get forward return columns
        return_cols = [col for col in factor_data.columns if col.endswith('D')]
        
        # Quantile returns
        quantile_returns = {}
        
        for col in return_cols:
            if col in factor_data.columns:
                # Mean returns by quantile
                qret = factor_data.groupby(['date', 'factor_quantile'])[col].mean().unstack()
                
                if long_short:
                    # Demean by cross-sectional average (market neutral)
                    market_ret = factor_data.groupby('date')[col].mean()
                    qret = qret.sub(market_ret, axis=0)
                
                quantile_returns[col] = qret
        
        returns_results['quantile_returns'] = quantile_returns
        
        # Summary statistics
        summary_stats = {}
        for col, qret in quantile_returns.items():
            stats = {}
            for q in qret.columns:
                q_series = qret[q].dropna()
                stats[f'Q{q}'] = {
                    'mean': q_series.mean(),
                    'std': q_series.std(),
                    'sharpe': q_series.mean() / q_series.std() * np.sqrt(252) if q_series.std() > 0 else 0,
                    'positive_rate': (q_series > 0).mean()
                }
            
            # Top minus bottom
            if len(qret.columns) >= 2:
                top_bottom = qret.iloc[:, -1] - qret.iloc[:, 0]
                stats['top_minus_bottom'] = {
                    'mean': top_bottom.mean(),
                    'std': top_bottom.std(),
                    'sharpe': top_bottom.mean() / top_bottom.std() * np.sqrt(252) if top_bottom.std() > 0 else 0,
                    'positive_rate': (top_bottom > 0).mean()
                }
            
            summary_stats[col] = stats
        
        returns_results['summary_stats'] = summary_stats
        
        return returns_results
    
    def _calculate_quantile_analysis(self, factor_data):
        """Analyze quantile characteristics and performance."""
        if 'factor_quantile' not in factor_data.columns:
            return {}
        
        quantile_analysis = {}
        
        # Factor values by quantile
        factor_by_quantile = factor_data.groupby('factor_quantile')['factor'].agg([
            'count', 'mean', 'std', 'min', 'max'
        ])
        quantile_analysis['factor_distribution'] = factor_by_quantile
        
        # Quantile turnover (if we have multiple dates)
        dates = factor_data.index.get_level_values('date').unique()
        if len(dates) > 1:
            turnover_data = []
            
            for i, date in enumerate(dates[1:], 1):
                prev_date = dates[i-1]
                
                # Get quantile membership for consecutive dates
                prev_q = factor_data.loc[prev_date, 'factor_quantile'] if prev_date in factor_data.index.get_level_values('date') else None
                curr_q = factor_data.loc[date, 'factor_quantile'] if date in factor_data.index.get_level_values('date') else None
                
                if prev_q is not None and curr_q is not None:
                    # Find common assets
                    common_assets = prev_q.index.intersection(curr_q.index)
                    
                    if len(common_assets) > 0:
                        # Calculate turnover for each quantile
                        for q in prev_q.unique():
                            if q in curr_q.values:
                                prev_in_q = set(prev_q[prev_q == q].index)
                                curr_in_q = set(curr_q[curr_q == q].index)
                                
                                if len(prev_in_q) > 0:
                                    # Fraction of previous quantile assets not in current quantile
                                    turnover = 1 - len(prev_in_q.intersection(curr_in_q)) / len(prev_in_q)
                                    turnover_data.append({
                                        'date': date,
                                        'quantile': q,
                                        'turnover': turnover
                                    })
            
            if turnover_data:
                turnover_df = pd.DataFrame(turnover_data)
                quantile_analysis['turnover'] = turnover_df.groupby('quantile')['turnover'].agg([
                    'mean', 'std', 'min', 'max'
                ])
        
        return quantile_analysis
    
    def _calculate_factor_decay(self, factor_data):
        """Analyze how factor predictive power decays over time."""
        return_cols = [col for col in factor_data.columns if col.endswith('D')]
        
        if len(return_cols) < 2:
            return {}
        
        # Calculate IC for each period
        def period_ic(group):
            ics = {}
            for col in return_cols:
                if col in group.columns and not group[col].isna().all():
                    corr = group['factor'].corr(group[col], method='spearman')
                    ics[col] = corr
            return pd.Series(ics)
        
        daily_ic = factor_data.groupby('date').apply(period_ic)
        
        # Average IC by period
        mean_ic = daily_ic.mean()
        
        # Create decay analysis
        periods = []
        ic_values = []
        
        for col in return_cols:
            if col in mean_ic.index:
                # Extract period number
                period = int(col.replace('D', ''))
                periods.append(period)
                ic_values.append(mean_ic[col])
        
        decay_analysis = pd.DataFrame({
            'period': periods,
            'mean_ic': ic_values
        }).sort_values('period')
        
        return {'ic_decay': decay_analysis}
    
    def generate_report(self, save_path=None):
        """
        Generate a comprehensive factor analysis report.
        
        Parameters:
        -----------
        save_path : str, optional
            Path to save the report (HTML or text format)
        """
        if not self.factor_analysis_results:
            print("No analysis results found. Run analyze_factor_performance() first.")
            return
        
        print("\n" + "="*60)
        print("FACTOR ANALYSIS REPORT")
        print("="*60)
        
        results = self.factor_analysis_results
        
        # Basic Statistics
        if 'basic_stats' in results:
            print("\n1. BASIC STATISTICS")
            print("-" * 30)
            
            stats = results['basic_stats']
            
            if 'date_coverage' in stats:
                dc = stats['date_coverage']
                print(f"Analysis Period: {dc['start_date'].strftime('%Y-%m-%d')} to {dc['end_date'].strftime('%Y-%m-%d')}")
                print(f"Trading Days: {dc['trading_days']}")
            
            if 'asset_coverage' in stats:
                ac = stats['asset_coverage']
                print(f"Unique Assets: {ac['unique_assets']}")
                print(f"Avg Assets per Day: {ac['avg_assets_per_day']:.1f}")
            
            if 'factor_stats' in stats:
                print(f"\nFactor Distribution:")
                print(stats['factor_stats'].to_string())
        
        # IC Analysis
        if 'ic_analysis' in results and 'ic_stats' in results['ic_analysis']:
            print("\n2. INFORMATION COEFFICIENT ANALYSIS")
            print("-" * 40)
            
            ic_stats = results['ic_analysis']['ic_stats']
            print(ic_stats.round(4).to_string())
            
            # Interpretation
            print("\nInterpretation:")
            for period in ic_stats.index:
                mean_ic = ic_stats.loc[period, 'mean']
                ir = ic_stats.loc[period, 'ir']
                
                if abs(mean_ic) > 0.1:
                    strength = "Strong"
                elif abs(mean_ic) > 0.05:
                    strength = "Moderate"
                else:
                    strength = "Weak"
                
                direction = "positive" if mean_ic > 0 else "negative"
                
                print(f"  {period}: {strength} {direction} predictive power (IC={mean_ic:.3f}, IR={ir:.3f})")
        
        # Returns Analysis
        if 'returns_analysis' in results and 'summary_stats' in results['returns_analysis']:
            print("\n3. RETURNS ANALYSIS")
            print("-" * 25)
            
            for period, stats in results['returns_analysis']['summary_stats'].items():
                print(f"\n{period} Returns:")
                
                if 'top_minus_bottom' in stats:
                    tmb = stats['top_minus_bottom']
                    print(f"  Top-Bottom Spread: {tmb['mean']*100:.2f}% (Sharpe: {tmb['sharpe']:.2f})")
                
                # Show quantile performance
                quantile_stats = [(k, v) for k, v in stats.items() if k.startswith('Q')]
                if quantile_stats:
                    print("  Quantile Performance (annualized):")
                    for q_name, q_stats in quantile_stats:
                        mean_ret = q_stats['mean'] * 252 * 100  # Annualized %
                        sharpe = q_stats['sharpe']
                        print(f"    {q_name}: {mean_ret:+6.1f}% (Sharpe: {sharpe:+5.2f})")
        
        # Factor Decay
        if 'decay_analysis' in results and 'ic_decay' in results['decay_analysis']:
            print("\n4. FACTOR DECAY ANALYSIS")
            print("-" * 30)
            
            decay = results['decay_analysis']['ic_decay']
            print("Period-wise Mean IC:")
            for _, row in decay.iterrows():
                print(f"  {int(row['period']):2d}D: {row['mean_ic']:+6.3f}")
        
        # Summary and Recommendations
        print("\n5. SUMMARY & RECOMMENDATIONS")
        print("-" * 35)
        
        # Overall factor quality assessment
        if 'ic_analysis' in results and 'ic_stats' in results['ic_analysis']:
            ic_stats = results['ic_analysis']['ic_stats']
            
            # Use 1-day IC for primary assessment
            primary_period = '1D' if '1D' in ic_stats.index else ic_stats.index[0]
            primary_ic = ic_stats.loc[primary_period, 'mean']
            primary_ir = ic_stats.loc[primary_period, 'ir']
            
            print(f"Primary IC ({primary_period}): {primary_ic:+.3f} (IR: {primary_ir:+.3f})")
            
            # Quality assessment
            if abs(primary_ic) > 0.1 and primary_ir > 1.0:
                quality = "EXCELLENT"
            elif abs(primary_ic) > 0.05 and primary_ir > 0.5:
                quality = "GOOD"
            elif abs(primary_ic) > 0.02 and primary_ir > 0.2:
                quality = "MODERATE"
            else:
                quality = "POOR"
            
            print(f"Factor Quality: {quality}")
            
            # Recommendations
            print("\nRecommendations:")
            
            if quality in ["EXCELLENT", "GOOD"]:
                print("✓ Factor shows strong predictive power")
                print("✓ Suitable for portfolio construction")
                
                # Suggest optimal holding period
                if 'decay_analysis' in results:
                    decay = results['decay_analysis']['ic_decay']
                    if not decay.empty:
                        best_period = decay.loc[decay['mean_ic'].abs().idxmax(), 'period']
                        print(f"✓ Optimal holding period: ~{int(best_period)} days")
                
            elif quality == "MODERATE":
                print("⚠ Factor shows moderate predictive power")
                print("⚠ Consider combining with other factors")
                print("⚠ Monitor performance closely")
                
            else:
                print("✗ Factor shows weak predictive power")
                print("✗ Not recommended for live trading")
                print("✗ Consider factor engineering improvements")
        
        print("\n" + "="*60)
        
        # Save report if requested
        if save_path:
            # This would save the report - implementation depends on format
            print(f"\nReport would be saved to: {save_path}")
    
    def plot_analysis_results(self, figsize=(15, 12)):
        """
        Create comprehensive visualization of analysis results.
        
        Parameters:
        -----------
        figsize : tuple
            Figure size (width, height)
        """
        if not self.factor_analysis_results:
            print("No analysis results to plot. Run analyze_factor_performance() first.")
            return
        
        fig, axes = plt.subplots(2, 3, figsize=figsize)
        fig.suptitle('Factor Analysis Results', fontsize=16, fontweight='bold')
        
        results = self.factor_analysis_results
        
        # 1. Factor Distribution
        if self.factor_data is not None:
            ax = axes[0, 0]
            self.factor_data['factor'].hist(bins=50, ax=ax, alpha=0.7)
            ax.set_title('Factor Distribution')
            ax.set_xlabel('Factor Value')
            ax.set_ylabel('Frequency')
        
        # 2. IC Time Series
        if 'ic_analysis' in results and 'daily_ic' in results['ic_analysis']:
            ax = axes[0, 1]
            daily_ic = results['ic_analysis']['daily_ic']
            
            if not daily_ic.empty and '1D' in daily_ic.columns:
                daily_ic['1D'].plot(ax=ax, alpha=0.7)
                ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
                ax.set_title('Daily Information Coefficient (1D)')
                ax.set_ylabel('IC')
        
        # 3. IC Decay
        if 'decay_analysis' in results and 'ic_decay' in results['decay_analysis']:
            ax = axes[0, 2]
            decay = results['decay_analysis']['ic_decay']
            
            if not decay.empty:
                ax.plot(decay['period'], decay['mean_ic'], marker='o')
                ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
                ax.set_title('IC Decay Over Time')
                ax.set_xlabel('Period (Days)')
                ax.set_ylabel('Mean IC')
        
        # 4. Quantile Returns
        if 'returns_analysis' in results and 'quantile_returns' in results['returns_analysis']:
            ax = axes[1, 0]
            qret = results['returns_analysis']['quantile_returns']
            
            if '1D' in qret:
                qret_data = qret['1D']
                cumret = (1 + qret_data).cumprod()
                
                for col in cumret.columns:
                    cumret[col].plot(ax=ax, label=f'Q{col}', alpha=0.8)
                
                ax.set_title('Cumulative Returns by Quantile (1D)')
                ax.set_ylabel('Cumulative Return')
                ax.legend()
        
        # 5. Returns Statistics
        if 'returns_analysis' in results and 'summary_stats' in results['returns_analysis']:
            ax = axes[1, 1]
            
            # Create a summary plot of Sharpe ratios
            summary = results['returns_analysis']['summary_stats']
            
            if '1D' in summary:
                stats_1d = summary['1D']
                quantile_sharpes = []
                quantile_labels = []
                
                for k, v in stats_1d.items():
                    if k.startswith('Q') and 'sharpe' in v:
                        quantile_labels.append(k)
                        quantile_sharpes.append(v['sharpe'])
                
                if quantile_sharpes:
                    bars = ax.bar(quantile_labels, quantile_sharpes, alpha=0.7)
                    ax.axhline(y=0, color='black', linestyle='-', alpha=0.3)
                    ax.set_title('Sharpe Ratios by Quantile')
                    ax.set_ylabel('Sharpe Ratio')
                    
                    # Color bars based on value
                    for bar, sharpe in zip(bars, quantile_sharpes):
                        color = 'green' if sharpe > 0 else 'red'
                        bar.set_color(color)
        
        # 6. Factor Statistics
        ax = axes[1, 2]
        if 'basic_stats' in results and 'quantile_stats' in results['basic_stats']:
            qstats = results['basic_stats']['quantile_stats']
            
            if not qstats.empty:
                qstats['mean'].plot(kind='bar', ax=ax, alpha=0.7)
                ax.set_title('Mean Factor Value by Quantile')
                ax.set_xlabel('Quantile')
                ax.set_ylabel('Mean Factor Value')
                ax.tick_params(axis='x', rotation=0)
        
        plt.tight_layout()
        plt.show()


# Example usage and demonstration
def run_factor_analysis_example():
    """
    Demonstrate the complete factor analysis workflow.
    """
    print("Running Factor Analysis Example...")
    
    # Initialize workflow
    workflow = FactorAnalysisWorkflow(
        start_date='2022-01-01',
        end_date='2023-12-31'
    )
    
    try:
        # 1. Load data
        workflow.load_price_data()
        
        # 2. Create a momentum factor
        momentum_factor = workflow.create_momentum_factor(lookback_period=252, skip_days=21)
        
        # 3. Prepare factor data
        factor_data = workflow.prepare_factor_data(
            momentum_factor,
            periods=(1, 5, 10),
            quantiles=5
        )
        
        # 4. Analyze performance
        results = workflow.analyze_factor_performance(long_short=True)
        
        # 5. Generate report
        workflow.generate_report()
        
        # 6. Create visualizations
        workflow.plot_analysis_results()
        
        return workflow
        
    except Exception as e:
        print(f"Error in example execution: {e}")
        return None


if __name__ == "__main__":
    # Run the example
    example_workflow = run_factor_analysis_example()