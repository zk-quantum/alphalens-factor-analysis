"""Basic tests for the Alphalens Factor Analysis Framework."""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add the parent directory to the path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from alphalens_factor_analysis_workflow import FactorAnalysisWorkflow


class TestFactorAnalysisWorkflow:
    """Test cases for FactorAnalysisWorkflow class."""
    
    def setup_method(self):
        """Set up test fixtures before each test method."""
        self.workflow = FactorAnalysisWorkflow()
        
        # Create simple test data
        dates = pd.date_range('2023-01-01', '2023-06-30', freq='D')
        dates = dates[dates.dayofweek < 5]  # Business days only
        assets = ['TEST_A', 'TEST_B', 'TEST_C', 'TEST_D', 'TEST_E']
        
        # Generate some test price data
        np.random.seed(42)  # For reproducible tests
        n_days = len(dates)
        n_assets = len(assets)
        
        # Create random walk prices
        returns = np.random.normal(0.001, 0.02, size=(n_days, n_assets))
        prices = pd.DataFrame(returns, index=dates, columns=assets)
        prices = (1 + prices).cumprod() * 100  # Start at $100
        
        self.test_prices = prices
        self.workflow.prices = prices
        self.workflow.universe = assets
        self.workflow.start_date = dates.min()
        self.workflow.end_date = dates.max()
    
    def test_initialization(self):
        """Test workflow initialization."""
        workflow = FactorAnalysisWorkflow()
        assert workflow.universe is not None
        assert len(workflow.universe) > 0
        assert workflow.risk_free_rate == 0.02
        assert workflow.benchmark == 'SPY'
    
    def test_custom_initialization(self):
        """Test workflow initialization with custom parameters."""
        custom_universe = ['AAPL', 'MSFT', 'GOOGL']
        workflow = FactorAnalysisWorkflow(
            universe=custom_universe,
            start_date='2023-01-01',
            end_date='2023-12-31',
            risk_free_rate=0.03
        )
        
        assert workflow.universe == custom_universe
        assert workflow.risk_free_rate == 0.03
        assert workflow.start_date == pd.to_datetime('2023-01-01')
        assert workflow.end_date == pd.to_datetime('2023-12-31')
    
    def test_forward_returns_calculation(self):
        """Test forward returns calculation."""
        forward_returns = self.workflow.compute_forward_returns(periods=(1, 5))
        
        assert isinstance(forward_returns, pd.DataFrame)
        assert '1D' in forward_returns.columns
        assert '5D' in forward_returns.columns
        assert len(forward_returns) == len(self.test_prices)
        
        # Check that forward returns are reasonable (not all NaN)
        assert not forward_returns['1D'].isna().all()
    
    def test_momentum_factor_creation(self):
        """Test momentum factor creation."""
        factor = self.workflow.create_momentum_factor(
            lookback_period=20,  # Short period for test data
            skip_days=1
        )
        
        assert isinstance(factor, pd.DataFrame)
        assert 'factor' in factor.columns
        assert len(factor) > 0
        
        # Check index structure
        assert factor.index.names == ['date', 'asset']
        
        # Check that factor values are reasonable
        assert not factor['factor'].isna().all()
    
    def test_mean_reversion_factor_creation(self):
        """Test mean reversion factor creation."""
        factor = self.workflow.create_mean_reversion_factor(
            short_window=5,
            long_window=10
        )
        
        assert isinstance(factor, pd.DataFrame)
        assert 'factor' in factor.columns
        assert len(factor) > 0
        assert factor.index.names == ['date', 'asset']
    
    def test_volatility_factor_creation(self):
        """Test volatility factor creation."""
        factor = self.workflow.create_volatility_factor(
            window=10,
            inverse=True
        )
        
        assert isinstance(factor, pd.DataFrame)
        assert 'factor' in factor.columns
        assert len(factor) > 0
        assert factor.index.names == ['date', 'asset']
    
    def test_factor_data_preparation(self):
        """Test factor data preparation."""
        # Create a simple factor
        factor = self.workflow.create_momentum_factor(lookback_period=10, skip_days=1)
        
        # Prepare factor data
        factor_data = self.workflow.prepare_factor_data(
            factor,
            periods=(1, 5),
            quantiles=3  # Use fewer quantiles for small test data
        )
        
        assert isinstance(factor_data, pd.DataFrame)
        assert 'factor' in factor_data.columns
        assert '1D' in factor_data.columns
        assert '5D' in factor_data.columns
        assert 'factor_quantile' in factor_data.columns
        
        # Check quantiles are properly assigned
        unique_quantiles = factor_data['factor_quantile'].unique()
        assert len(unique_quantiles) <= 3  # Should not exceed requested quantiles
        assert all(q in [1, 2, 3] for q in unique_quantiles)
    
    def test_basic_stats_calculation(self):
        """Test basic statistics calculation."""
        # Create and prepare factor data
        factor = self.workflow.create_momentum_factor(lookback_period=10, skip_days=1)
        factor_data = self.workflow.prepare_factor_data(factor, periods=(1,), quantiles=3)
        
        # Calculate basic stats
        basic_stats = self.workflow._calculate_basic_stats(factor_data)
        
        assert 'factor_stats' in basic_stats
        assert 'date_coverage' in basic_stats
        assert 'asset_coverage' in basic_stats
        
        # Check that stats contain expected fields
        factor_stats = basic_stats['factor_stats']
        assert 'mean' in factor_stats
        assert 'std' in factor_stats
        assert 'count' in factor_stats
    
    def test_ic_analysis(self):
        """Test Information Coefficient analysis."""
        # Create and prepare factor data
        factor = self.workflow.create_momentum_factor(lookback_period=10, skip_days=1)
        factor_data = self.workflow.prepare_factor_data(factor, periods=(1,), quantiles=3)
        
        # Calculate IC analysis
        ic_analysis = self.workflow._calculate_ic_analysis(factor_data)
        
        assert 'daily_ic' in ic_analysis
        assert isinstance(ic_analysis['daily_ic'], pd.DataFrame)
        
        if len(ic_analysis['daily_ic']) > 0:
            assert '1D' in ic_analysis['daily_ic'].columns
    
    def test_returns_analysis(self):
        """Test returns analysis."""
        # Create and prepare factor data
        factor = self.workflow.create_momentum_factor(lookback_period=10, skip_days=1)
        factor_data = self.workflow.prepare_factor_data(factor, periods=(1,), quantiles=3)
        
        # Calculate returns analysis
        returns_analysis = self.workflow._calculate_returns_analysis(factor_data, long_short=True)
        
        assert 'quantile_returns' in returns_analysis
        assert 'summary_stats' in returns_analysis
        
        if '1D' in returns_analysis['quantile_returns']:
            quantile_returns = returns_analysis['quantile_returns']['1D']
            assert isinstance(quantile_returns, pd.DataFrame)
    
    def test_complete_analysis_workflow(self):
        """Test complete analysis workflow."""
        # Create factor
        factor = self.workflow.create_momentum_factor(lookback_period=15, skip_days=2)
        
        # Prepare data
        factor_data = self.workflow.prepare_factor_data(factor, periods=(1, 5), quantiles=3)
        
        # Run complete analysis
        results = self.workflow.analyze_factor_performance(factor_data, long_short=True)
        
        # Check that all analysis components are present
        expected_components = [
            'basic_stats', 
            'ic_analysis', 
            'returns_analysis', 
            'quantile_analysis', 
            'decay_analysis'
        ]
        
        for component in expected_components:
            assert component in results, f"Missing analysis component: {component}"
    
    def test_error_handling_empty_data(self):
        """Test error handling with empty data."""
        # Create empty workflow
        empty_workflow = FactorAnalysisWorkflow()
        
        # Should raise error when trying to create factor without data
        with pytest.raises((ValueError, AttributeError)):
            empty_workflow.create_momentum_factor()
    
    def test_error_handling_invalid_parameters(self):
        """Test error handling with invalid parameters."""
        # Test invalid lookback period
        with pytest.raises((ValueError, TypeError)):
            self.workflow.create_momentum_factor(lookback_period=-10)
        
        # Test invalid quantiles
        with pytest.raises((ValueError, TypeError)):
            factor = self.workflow.create_momentum_factor(lookback_period=10)
            self.workflow.prepare_factor_data(factor, quantiles=0)


class TestUtilityFunctions:
    """Test utility functions and edge cases."""
    
    def test_default_universe(self):
        """Test default universe generation."""
        workflow = FactorAnalysisWorkflow()
        default_universe = workflow._get_default_universe()
        
        assert isinstance(default_universe, list)
        assert len(default_universe) > 10  # Should have reasonable number of assets
        assert 'AAPL' in default_universe  # Should contain major stocks
        assert 'MSFT' in default_universe


# Integration tests that might require internet connection
@pytest.mark.integration
class TestDataIntegration:
    """Integration tests that require external data sources."""
    
    def test_real_data_loading(self):
        """Test loading real market data (requires internet)."""
        workflow = FactorAnalysisWorkflow(
            universe=['AAPL', 'MSFT'],  # Small universe for testing
            start_date='2023-01-01',
            end_date='2023-01-31'  # Short period for testing
        )
        
        try:
            workflow.load_price_data()
            assert workflow.prices is not None
            assert len(workflow.prices.columns) <= 2  # Should not exceed requested universe
            assert len(workflow.prices) > 0
        except Exception as e:
            pytest.skip(f"Skipping real data test due to: {e}")


if __name__ == "__main__":
    # Run basic tests if executed directly
    pytest.main([__file__, "-v"])