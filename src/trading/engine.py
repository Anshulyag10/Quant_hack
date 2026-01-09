import pandas as pd
from typing import List, Optional, Dict
from datetime import datetime
from .order import Order, OrderType, OrderStatus, OrderSide
from .strategies import TradingStrategy


class TradingEngine:
    
    def __init__(self, strategy: TradingStrategy):
        self.strategy = strategy
        self.active_orders: List[Order] = []
        self.filled_orders: List[Order] = []
        self.market_data_cache: Dict[str, pd.DataFrame] = {}
        self.latest_prices: Dict[str, float] = {}
        
    def process_tick(self, tick: dict):
        symbol = tick['symbol']
        price = tick.get('price', tick.get('close', 0))
        
        self.latest_prices[symbol] = price
        
        if symbol not in self.market_data_cache:
            self.market_data_cache[symbol] = pd.DataFrame()
        
        new_row = pd.DataFrame([{
            'timestamp': tick.get('timestamp'),
            'symbol': symbol,
            'price': price,
            'close': price,
            'open': tick.get('open', price),
            'high': tick.get('high', price),
            'low': tick.get('low', price)
        }])
        
        self.market_data_cache[symbol] = pd.concat([
            self.market_data_cache[symbol], 
            new_row
        ], ignore_index=True)
        
        if len(self.market_data_cache[symbol]) > 1000:
            self.market_data_cache[symbol] = self.market_data_cache[symbol].iloc[-1000:]
        
        self.strategy.update_data(tick)
        
        self._process_pending_orders(tick)
        
        signals = self.strategy.generate_signals(symbol, self.market_data_cache[symbol])
        for order in signals:
            self.submit_order(order)
    
    def process_batch_data(self, data: pd.DataFrame):
        for symbol in data['symbol'].unique():
            symbol_data = data[data['symbol'] == symbol].copy()
            self.market_data_cache[symbol] = symbol_data
            
            if len(symbol_data) > 0:
                self.latest_prices[symbol] = symbol_data.iloc[-1]['close']
                
                signals = self.strategy.generate_signals(symbol, symbol_data)
                for order in signals:
                    self.submit_order(order)
    
    def submit_order(self, order: Order):
        if order.order_type == OrderType.MARKET:
            if order.symbol in self.latest_prices:
                fill_price = self.latest_prices[order.symbol]
                order.fill(order.quantity, fill_price)
                self.filled_orders.append(order)
                return
        
        self.active_orders.append(order)
    
    def _process_pending_orders(self, tick: dict):
        symbol = tick['symbol']
        price = tick.get('price', tick.get('close', 0))
        
        orders_to_remove = []
        
        for order in self.active_orders:
            if order.symbol != symbol:
                continue
            
            should_fill = False
            
            if order.order_type == OrderType.LIMIT:
                if order.side == OrderSide.BUY and price <= order.price:
                    should_fill = True
                elif order.side == OrderSide.SELL and price >= order.price:
                    should_fill = True
            
            elif order.order_type == OrderType.STOP:
                if order.side == OrderSide.BUY and price >= order.stop_price:
                    should_fill = True
                elif order.side == OrderSide.SELL and price <= order.stop_price:
                    should_fill = True
            
            if should_fill:
                order.fill(order.quantity, price)
                self.filled_orders.append(order)
                orders_to_remove.append(order)
        
        for order in orders_to_remove:
            self.active_orders.remove(order)
    
    def get_order_history(self) -> List[Order]:
        return self.filled_orders.copy()
    
    def get_active_orders(self) -> List[Order]:
        return self.active_orders.copy()
