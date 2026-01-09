import matplotlib.pyplot as plt
import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime


class Visualizer:
    
    def __init__(self, style: str = 'seaborn-v0_8-darkgrid'):
        try:
            plt.style.use(style)
        except:
            plt.style.use('default')
    
    def plot_price_history(self, data: pd.DataFrame, symbol: str, save_path: Optional[str] = None):
        fig, ax = plt.subplots(figsize=(12, 6))
        
        symbol_data = data[data['symbol'] == symbol]
        if 'close' in symbol_data.columns:
            ax.plot(symbol_data['timestamp'], symbol_data['close'], label='Close Price', linewidth=1.5)
        elif 'price' in symbol_data.columns:
            ax.plot(symbol_data['timestamp'], symbol_data['price'], label='Price', linewidth=1.5)
        
        ax.set_xlabel('Time')
        ax.set_ylabel('Price')
        ax.set_title(f'{symbol} Price History')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        
        plt.close()
    
    def plot_portfolio_value(self, timestamps: List[datetime], values: List[float], save_path: Optional[str] = None):
        fig, ax = plt.subplots(figsize=(12, 6))
        
        ax.plot(timestamps, values, label='Portfolio Value', color='green', linewidth=2)
        ax.fill_between(timestamps, values, alpha=0.3, color='green')
        
        ax.set_xlabel('Time')
        ax.set_ylabel('Portfolio Value ($)')
        ax.set_title('Portfolio Value Over Time')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        
        plt.close()
    
    def plot_pnl(self, timestamps: List[datetime], unrealized: List[float], realized: List[float], save_path: Optional[str] = None):
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
        
        ax1.plot(timestamps, unrealized, label='Unrealized P&L', color='blue', linewidth=2)
        ax1.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        ax1.fill_between(timestamps, unrealized, alpha=0.3, color='blue')
        ax1.set_xlabel('Time')
        ax1.set_ylabel('Unrealized P&L ($)')
        ax1.set_title('Unrealized P&L Over Time')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        ax2.plot(timestamps, realized, label='Realized P&L', color='orange', linewidth=2)
        ax2.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        ax2.fill_between(timestamps, realized, alpha=0.3, color='orange')
        ax2.set_xlabel('Time')
        ax2.set_ylabel('Realized P&L ($)')
        ax2.set_title('Realized P&L Over Time')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        
        plt.close()
    
    def plot_exposure(self, asset_exposures: Dict[str, float], save_path: Optional[str] = None):
        if not asset_exposures:
            return
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        symbols = list(asset_exposures.keys())
        exposures = list(asset_exposures.values())
        
        colors = plt.cm.Set3(range(len(symbols)))
        ax.bar(symbols, exposures, color=colors)
        
        ax.set_xlabel('Symbol')
        ax.set_ylabel('Exposure ($)')
        ax.set_title('Portfolio Exposure by Asset')
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        
        plt.close()
    
    def plot_strategy_signals(self, data: pd.DataFrame, symbol: str, buy_signals: List[int], sell_signals: List[int], save_path: Optional[str] = None):
        fig, ax = plt.subplots(figsize=(14, 7))
        
        symbol_data = data[data['symbol'] == symbol].reset_index(drop=True)
        prices = symbol_data['close'] if 'close' in symbol_data.columns else symbol_data['price']
        
        ax.plot(prices.index, prices, label='Price', color='black', linewidth=1.5, alpha=0.7)
        
        if buy_signals:
            ax.scatter([i for i in buy_signals if i < len(prices)], 
                      [prices.iloc[i] for i in buy_signals if i < len(prices)],
                      marker='^', color='green', s=100, label='Buy Signal', zorder=5)
        
        if sell_signals:
            ax.scatter([i for i in sell_signals if i < len(prices)],
                      [prices.iloc[i] for i in sell_signals if i < len(prices)],
                      marker='v', color='red', s=100, label='Sell Signal', zorder=5)
        
        ax.set_xlabel('Time Index')
        ax.set_ylabel('Price')
        ax.set_title(f'{symbol} Price with Trading Signals')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        else:
            plt.show()
        
        plt.close()
