import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Optional


class MarketDataGenerator:
    
    def __init__(self, symbols: List[str], initial_prices: Optional[dict] = None, seed: Optional[int] = None):
        self.symbols = symbols
        self.seed = seed
        if seed:
            np.random.seed(seed)
        
        if initial_prices:
            self.current_prices = initial_prices.copy()
        else:
            self.current_prices = {symbol: np.random.uniform(50, 500) for symbol in symbols}
        
        self.volatility = {symbol: np.random.uniform(0.01, 0.03) for symbol in symbols}
        self.drift = {symbol: np.random.uniform(-0.0005, 0.0005) for symbol in symbols}
        
    def generate_random_walk(self, symbol: str, num_steps: int = 1000, interval: str = '1min') -> pd.DataFrame:
        if interval == '1min':
            freq = timedelta(minutes=1)
        elif interval == '5min':
            freq = timedelta(minutes=5)
        elif interval == '1h':
            freq = timedelta(hours=1)
        else:
            freq = timedelta(days=1)
        
        timestamps = [datetime.now() + i * freq for i in range(num_steps)]
        
        S0 = self.current_prices[symbol]
        mu = self.drift[symbol]
        sigma = self.volatility[symbol]
        
        dt = 1
        returns = np.random.normal(mu * dt, sigma * np.sqrt(dt), num_steps)
        
        prices = S0 * np.exp(np.cumsum(returns))
        
        data = []
        for i, price in enumerate(prices):
            high = price * (1 + abs(np.random.normal(0, sigma/2)))
            low = price * (1 - abs(np.random.normal(0, sigma/2)))
            open_price = prices[i-1] if i > 0 else S0
            close_price = price
            
            base_volume = 1000000
            volume = int(base_volume * np.random.uniform(0.5, 2.0))
            
            data.append({
                'timestamp': timestamps[i],
                'symbol': symbol,
                'open': open_price,
                'high': max(open_price, high, close_price),
                'low': min(open_price, low, close_price),
                'close': close_price,
                'volume': volume
            })
        
        df = pd.DataFrame(data)
        self.current_prices[symbol] = prices[-1]
        return df
    
    def generate_batch_data(self, num_steps: int = 1000, interval: str = '1min') -> pd.DataFrame:
        all_data = []
        for symbol in self.symbols:
            symbol_data = self.generate_random_walk(symbol, num_steps, interval)
            all_data.append(symbol_data)
        
        return pd.concat(all_data, ignore_index=True)
    
    def generate_next_tick(self, symbol: str) -> dict:
        S0 = self.current_prices[symbol]
        mu = self.drift[symbol]
        sigma = self.volatility[symbol]
        
        dt = 1
        returns = np.random.normal(mu * dt, sigma * np.sqrt(dt))
        new_price = S0 * np.exp(returns)
        
        self.current_prices[symbol] = new_price
        
        tick = {
            'timestamp': datetime.now(),
            'symbol': symbol,
            'price': new_price,
            'bid': new_price * (1 - sigma/10),
            'ask': new_price * (1 + sigma/10),
            'volume': int(np.random.uniform(100, 10000))
        }
        
        return tick
