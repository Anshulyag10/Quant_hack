from abc import ABC, abstractmethod
import pandas as pd
import numpy as np
from typing import Optional, List
from .order import Order, OrderType, OrderSide


class TradingStrategy(ABC):
    
    def __init__(self, name: str):
        self.name = name
        self.price_history = {}
    
    @abstractmethod
    def generate_signals(self, symbol: str, market_data: pd.DataFrame) -> List[Order]:
        pass
    
    def update_data(self, tick: dict):
        symbol = tick['symbol']
        
        if symbol not in self.price_history:
            self.price_history[symbol] = []
        
        price = tick.get('price', tick.get('close', 0))
        
        self.price_history[symbol].append({
            'timestamp': tick.get('timestamp'),
            'price': price
        })


class MovingAverageCrossover(TradingStrategy):
    
    def __init__(self, short_window: int = 10, long_window: int = 30, position_size: float = 100):
        super().__init__("MA Crossover")
        self.short_window = short_window
        self.long_window = long_window
        self.position_size = position_size
        self.positions = {}
    
    def generate_signals(self, symbol: str, market_data: pd.DataFrame) -> List[Order]:
        orders = []
        
        if len(market_data) < self.long_window:
            return orders
        
        prices = market_data['close'] if 'close' in market_data.columns else market_data['price']
        short_ma = prices.rolling(window=self.short_window).mean()
        long_ma = prices.rolling(window=self.long_window).mean()
        
        current_short = short_ma.iloc[-1]
        current_long = long_ma.iloc[-1]
        prev_short = short_ma.iloc[-2] if len(short_ma) > 1 else current_short
        prev_long = long_ma.iloc[-2] if len(long_ma) > 1 else current_long
        
        current_position = self.positions.get(symbol, 0)
        
        if prev_short <= prev_long and current_short > current_long and current_position <= 0:
            if current_position < 0:
                orders.append(Order(symbol, OrderSide.BUY, abs(current_position), OrderType.MARKET))
            orders.append(Order(symbol, OrderSide.BUY, self.position_size, OrderType.MARKET))
            self.positions[symbol] = self.position_size
        
        elif prev_short >= prev_long and current_short < current_long and current_position >= 0:
            if current_position > 0:
                orders.append(Order(symbol, OrderSide.SELL, current_position, OrderType.MARKET))
            orders.append(Order(symbol, OrderSide.SELL, self.position_size, OrderType.MARKET))
            self.positions[symbol] = -self.position_size
        
        return orders


class MomentumStrategy(TradingStrategy):
    
    def __init__(self, lookback_period: int = 20, threshold: float = 0.02, position_size: float = 100):
        super().__init__("Momentum")
        self.lookback_period = lookback_period
        self.threshold = threshold
        self.position_size = position_size
        self.positions = {}
    
    def generate_signals(self, symbol: str, market_data: pd.DataFrame) -> List[Order]:
        orders = []
        
        if len(market_data) < self.lookback_period:
            return orders
        
        prices = market_data['close'] if 'close' in market_data.columns else market_data['price']
        momentum = (prices.iloc[-1] - prices.iloc[-self.lookback_period]) / prices.iloc[-self.lookback_period]
        
        current_position = self.positions.get(symbol, 0)
        
        if momentum > self.threshold and current_position <= 0:
            if current_position < 0:
                orders.append(Order(symbol, OrderSide.BUY, abs(current_position), OrderType.MARKET))
            orders.append(Order(symbol, OrderSide.BUY, self.position_size, OrderType.MARKET))
            self.positions[symbol] = self.position_size
        
        elif momentum < -self.threshold and current_position >= 0:
            if current_position > 0:
                orders.append(Order(symbol, OrderSide.SELL, current_position, OrderType.MARKET))
            orders.append(Order(symbol, OrderSide.SELL, self.position_size, OrderType.MARKET))
            self.positions[symbol] = -self.position_size
        
        return orders


class MeanReversion(TradingStrategy):
    
    def __init__(self, window: int = 20, num_std: float = 2.0, position_size: float = 100):
        super().__init__("Mean Reversion")
        self.window = window
        self.num_std = num_std
        self.position_size = position_size
        self.positions = {}
    
    def generate_signals(self, symbol: str, market_data: pd.DataFrame) -> List[Order]:
        orders = []
        
        if len(market_data) < self.window:
            return orders
        
        prices = market_data['close'] if 'close' in market_data.columns else market_data['price']
        rolling_mean = prices.rolling(window=self.window).mean()
        rolling_std = prices.rolling(window=self.window).std()
        
        upper_band = rolling_mean + (rolling_std * self.num_std)
        lower_band = rolling_mean - (rolling_std * self.num_std)
        
        current_price = prices.iloc[-1]
        current_position = self.positions.get(symbol, 0)
        
        if current_price < lower_band.iloc[-1] and current_position <= 0:
            if current_position < 0:
                orders.append(Order(symbol, OrderSide.BUY, abs(current_position), OrderType.MARKET))
            orders.append(Order(symbol, OrderSide.BUY, self.position_size, OrderType.MARKET))
            self.positions[symbol] = self.position_size
        
        elif current_price > upper_band.iloc[-1] and current_position >= 0:
            if current_position > 0:
                orders.append(Order(symbol, OrderSide.SELL, current_position, OrderType.MARKET))
            orders.append(Order(symbol, OrderSide.SELL, self.position_size, OrderType.MARKET))
            self.positions[symbol] = -self.position_size
        
        elif abs(current_price - rolling_mean.iloc[-1]) < rolling_std.iloc[-1] * 0.5:
            if current_position != 0:
                side = OrderSide.SELL if current_position > 0 else OrderSide.BUY
                orders.append(Order(symbol, side, abs(current_position), OrderType.MARKET))
                self.positions[symbol] = 0
        
        return orders
