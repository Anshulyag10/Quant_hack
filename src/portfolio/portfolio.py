from typing import Dict, List
from datetime import datetime
import sys
sys.path.insert(0, '../')
from trading.order import Order, OrderSide


class Position:
    
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.quantity = 0.0
        self.avg_price = 0.0
        self.realized_pnl = 0.0
        
    def update(self, quantity: float, price: float, side: OrderSide):
        if side == OrderSide.BUY:
            total_cost = self.avg_price * self.quantity + price * quantity
            self.quantity += quantity
            if self.quantity != 0:
                self.avg_price = total_cost / self.quantity
        else:
            if self.quantity > 0:
                pnl = (price - self.avg_price) * min(quantity, self.quantity)
                self.realized_pnl += pnl
                self.quantity -= quantity
                
                if self.quantity < 0:
                    self.avg_price = price
            elif self.quantity < 0:
                total_cost = self.avg_price * abs(self.quantity) + price * quantity
                self.quantity -= quantity
                if self.quantity != 0:
                    self.avg_price = total_cost / abs(self.quantity)
            else:
                self.quantity = -quantity
                self.avg_price = price
    
    def get_unrealized_pnl(self, current_price: float) -> float:
        if self.quantity == 0:
            return 0.0
        return (current_price - self.avg_price) * self.quantity
    
    def get_exposure(self, current_price: float) -> float:
        return abs(self.quantity * current_price)


class Portfolio:
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions: Dict[str, Position] = {}
        self.trade_history: List[dict] = []
        
    def update_from_order(self, order: Order):
        symbol = order.symbol
        
        if symbol not in self.positions:
            self.positions[symbol] = Position(symbol)
        
        self.positions[symbol].update(order.filled_quantity, order.filled_price, order.side)
        
        if order.side == OrderSide.BUY:
            self.cash -= order.filled_quantity * order.filled_price
        else:
            self.cash += order.filled_quantity * order.filled_price
        
        self.trade_history.append({
            'timestamp': order.filled_at or datetime.now(),
            'symbol': symbol,
            'side': order.side.value,
            'quantity': order.filled_quantity,
            'price': order.filled_price,
            'value': order.filled_quantity * order.filled_price
        })
    
    def get_position(self, symbol: str) -> Position:
        return self.positions.get(symbol, Position(symbol))
    
    def get_total_unrealized_pnl(self, current_prices: Dict[str, float]) -> float:
        total_pnl = 0.0
        for symbol, position in self.positions.items():
            if symbol in current_prices:
                total_pnl += position.get_unrealized_pnl(current_prices[symbol])
        return total_pnl
    
    def get_total_realized_pnl(self) -> float:
        return sum(pos.realized_pnl for pos in self.positions.values())
    
    def get_total_exposure(self, current_prices: Dict[str, float]) -> float:
        total_exposure = 0.0
        for symbol, position in self.positions.items():
            if symbol in current_prices:
                total_exposure += position.get_exposure(current_prices[symbol])
        return total_exposure
    
    def get_portfolio_value(self, current_prices: Dict[str, float]) -> float:
        positions_value = sum(
            pos.quantity * current_prices.get(symbol, pos.avg_price)
            for symbol, pos in self.positions.items()
        )
        return self.cash + positions_value
    
    def get_return(self, current_prices: Dict[str, float]) -> float:
        current_value = self.get_portfolio_value(current_prices)
        return ((current_value - self.initial_capital) / self.initial_capital) * 100
    
    def get_summary(self, current_prices: Dict[str, float]) -> dict:
        unrealized_pnl = self.get_total_unrealized_pnl(current_prices)
        realized_pnl = self.get_total_realized_pnl()
        total_exposure = self.get_total_exposure(current_prices)
        portfolio_value = self.get_portfolio_value(current_prices)
        
        asset_breakdown = {}
        for symbol, position in self.positions.items():
            if position.quantity != 0:
                current_price = current_prices.get(symbol, position.avg_price)
                asset_breakdown[symbol] = {
                    'quantity': position.quantity,
                    'avg_price': position.avg_price,
                    'current_price': current_price,
                    'unrealized_pnl': position.get_unrealized_pnl(current_price),
                    'realized_pnl': position.realized_pnl,
                    'exposure': position.get_exposure(current_price)
                }
        
        return {
            'initial_capital': self.initial_capital,
            'cash': self.cash,
            'portfolio_value': portfolio_value,
            'total_return': self.get_return(current_prices),
            'unrealized_pnl': unrealized_pnl,
            'realized_pnl': realized_pnl,
            'total_pnl': unrealized_pnl + realized_pnl,
            'total_exposure': total_exposure,
            'number_of_trades': len(self.trade_history),
            'active_positions': len([p for p in self.positions.values() if p.quantity != 0]),
            'asset_breakdown': asset_breakdown
        }
