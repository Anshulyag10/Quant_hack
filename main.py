import sys
import argparse
from datetime import datetime
from typing import List
import time

sys.path.insert(0, 'src')

from market_data import MarketDataGenerator, DataStream
from trading import TradingEngine, MovingAverageCrossover, MomentumStrategy, MeanReversion
from portfolio import Portfolio, RiskManager
from reporting import Visualizer, Reporter


class QuantQuest:
    
    def __init__(
        self,
        symbols: List[str],
        strategy_type: str = 'ma_crossover',
        initial_capital: float = 100000.0,
        mode: str = 'batch'
    ):
        self.symbols = symbols
        self.mode = mode
        
        self.data_generator = MarketDataGenerator(symbols, seed=42)
        self.portfolio = Portfolio(initial_capital)
        self.risk_manager = RiskManager()
        
        if strategy_type == 'ma_crossover':
            self.strategy = MovingAverageCrossover(short_window=10, long_window=30, position_size=100)
        elif strategy_type == 'momentum':
            self.strategy = MomentumStrategy(lookback_period=20, threshold=0.02, position_size=100)
        elif strategy_type == 'mean_reversion':
            self.strategy = MeanReversion(window=20, num_std=2.0, position_size=100)
        else:
            raise ValueError(f"Unknown strategy: {strategy_type}")
        
        self.engine = TradingEngine(self.strategy)
        self.visualizer = Visualizer()
        self.reporter = Reporter()
        
        self.portfolio_history = []
        self.timestamps = []
        
        print(f"\n{'='*70}")
        print(f"{'QuantQuest Trading Platform':^70}")
        print(f"{'='*70}")
        print(f"\nConfiguration:")
        print(f"  Symbols:          {', '.join(symbols)}")
        print(f"  Strategy:         {self.strategy.name}")
        print(f"  Initial Capital:  ${initial_capital:,.2f}")
        print(f"  Mode:             {mode.upper()}")
        print(f"{'='*70}\n")
    
    def run_batch_mode(self, num_steps: int = 500):
        print(f"Starting batch simulation with {num_steps} steps...\n")
        
        print("Generating market data...")
        market_data = self.data_generator.generate_batch_data(num_steps, interval='1min')
        
        print(f"Generated {len(market_data)} data points")
        print("\nProcessing market data and executing strategy...\n")
        
        for i, (idx, row) in enumerate(market_data.iterrows()):
            tick = row.to_dict()
            
            self.engine.process_tick(tick)
            
            for order in self.engine.filled_orders:
                if order not in [o for h in self.portfolio_history for o in h.get('orders', [])]:
                    self.portfolio.update_from_order(order)
            
            if i % 10 == 0:
                current_prices = self.engine.latest_prices
                portfolio_summary = self.portfolio.get_summary(current_prices)
                self.portfolio_history.append({
                    'timestamp': tick['timestamp'],
                    'value': portfolio_summary['portfolio_value'],
                    'unrealized_pnl': portfolio_summary['unrealized_pnl'],
                    'realized_pnl': portfolio_summary['realized_pnl'],
                    'orders': self.engine.filled_orders.copy()
                })
                self.timestamps.append(tick['timestamp'])
                
                if i % 100 == 0:
                    print(f"Progress: {i}/{len(market_data)} steps | "
                          f"Portfolio Value: ${portfolio_summary['portfolio_value']:,.2f} | "
                          f"Return: {portfolio_summary['total_return']:+.2f}%")
        
        print("\nSimulation complete!")
        self._generate_final_report(market_data)
    
    def run_stream_mode(self, duration: int = 100, interval: float = 0.5):
        print(f"Starting streaming mode for {duration} ticks...\n")
        
        tick_count = 0
        
        def process_tick(tick):
            nonlocal tick_count
            tick_count += 1
            
            self.engine.process_tick(tick)
            
            for order in self.engine.filled_orders:
                if order.order_id not in [o.order_id for h in self.portfolio_history for o in h.get('orders', [])]:
                    self.portfolio.update_from_order(order)
            
            current_prices = self.engine.latest_prices
            portfolio_summary = self.portfolio.get_summary(current_prices)
            
            if tick_count % 5 == 0:
                self.portfolio_history.append({
                    'timestamp': tick['timestamp'],
                    'value': portfolio_summary['portfolio_value'],
                    'unrealized_pnl': portfolio_summary['unrealized_pnl'],
                    'realized_pnl': portfolio_summary['realized_pnl'],
                    'orders': self.engine.filled_orders.copy()
                })
                self.timestamps.append(tick['timestamp'])
                
                self.reporter.print_live_update(portfolio_summary, current_prices)
            
            if tick_count >= duration:
                stream.stop_stream()
        
        stream = DataStream(self.data_generator)
        stream.start_stream(self.symbols, interval=interval, callback=process_tick)
        
        while stream.is_streaming:
            time.sleep(0.1)
        
        print("\nStream complete!")
        
        market_data = self.data_generator.generate_batch_data(100, interval='1min')
        self._generate_final_report(market_data)
    
    def _generate_final_report(self, market_data):
        print("\n" + "="*70)
        print("Generating final reports...")
        print("="*70 + "\n")
        
        current_prices = self.engine.latest_prices
        
        portfolio_summary = self.portfolio.get_summary(current_prices)
        print(self.reporter.generate_portfolio_report(portfolio_summary))
        
        print("\n" + self.reporter.generate_trade_log(self.engine.get_order_history(), limit=20))
        
        risk_metrics = self.risk_manager.get_risk_metrics(self.portfolio, current_prices)
        print("\n" + self.reporter.generate_risk_report(risk_metrics))
        
        if len(self.portfolio_history) > 1:
            print("\nGenerating visualizations...")
            
            values = [h['value'] for h in self.portfolio_history]
            self.visualizer.plot_portfolio_value(self.timestamps, values, 'portfolio_value.png')
            print("  ✓ Saved portfolio_value.png")
            
            unrealized = [h['unrealized_pnl'] for h in self.portfolio_history]
            realized = [h['realized_pnl'] for h in self.portfolio_history]
            self.visualizer.plot_pnl(self.timestamps, unrealized, realized, 'pnl_report.png')
            print("  ✓ Saved pnl_report.png")
            
            if len(self.symbols) > 0:
                self.visualizer.plot_price_history(market_data, self.symbols[0], f'{self.symbols[0]}_price_history.png')
                print(f"  ✓ Saved {self.symbols[0]}_price_history.png")
            
            asset_exposures = {
                symbol: details['exposure']
                for symbol, details in portfolio_summary['asset_breakdown'].items()
            }
            if asset_exposures:
                self.visualizer.plot_exposure(asset_exposures, 'portfolio_exposure.png')
                print("  ✓ Saved portfolio_exposure.png")
        
        print("\n" + "="*70)
        print("All reports generated successfully!")
        print("="*70 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='QuantQuest - Python-Based Simulated Trading Platform'
    )
    parser.add_argument(
        '--symbols',
        nargs='+',
        default=['AAPL', 'GOOGL', 'MSFT'],
        help='Trading symbols (default: AAPL GOOGL MSFT)'
    )
    parser.add_argument(
        '--strategy',
        choices=['ma_crossover', 'momentum', 'mean_reversion'],
        default='ma_crossover',
        help='Trading strategy (default: ma_crossover)'
    )
    parser.add_argument(
        '--capital',
        type=float,
        default=100000.0,
        help='Initial capital (default: 100000)'
    )
    parser.add_argument(
        '--mode',
        choices=['batch', 'stream'],
        default='batch',
        help='Execution mode (default: batch)'
    )
    parser.add_argument(
        '--steps',
        type=int,
        default=500,
        help='Number of steps for batch mode (default: 500)'
    )
    parser.add_argument(
        '--duration',
        type=int,
        default=100,
        help='Number of ticks for stream mode (default: 100)'
    )
    parser.add_argument(
        '--interval',
        type=float,
        default=0.5,
        help='Seconds between ticks in stream mode (default: 0.5)'
    )
    
    args = parser.parse_args()
    
    platform = QuantQuest(
        symbols=args.symbols,
        strategy_type=args.strategy,
        initial_capital=args.capital,
        mode=args.mode
    )
    
    if args.mode == 'batch':
        platform.run_batch_mode(num_steps=args.steps)
    else:
        platform.run_stream_mode(duration=args.duration, interval=args.interval)


if __name__ == '__main__':
    main()
