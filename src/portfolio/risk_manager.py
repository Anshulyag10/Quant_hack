from typing import Dict
from .portfolio import Portfolio


class RiskManager:
    
    def __init__(
        self,
        max_position_size: float = 0.2,
        max_total_exposure: float = 1.5,
        stop_loss_pct: float = 0.05,
        take_profit_pct: float = 0.10
    ):
        self.max_position_size = max_position_size
        self.max_total_exposure = max_total_exposure
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct
        
    def check_position_limit(self, portfolio: Portfolio, symbol: str, quantity: float, price: float, current_prices: Dict[str, float]) -> bool:
        portfolio_value = portfolio.get_portfolio_value(current_prices)
        position_value = abs(quantity * price)
        
        if position_value > portfolio_value * self.max_position_size:
            return False
        return True
    
    def check_exposure_limit(self, portfolio: Portfolio, current_prices: Dict[str, float]) -> bool:
        portfolio_value = portfolio.get_portfolio_value(current_prices)
        total_exposure = portfolio.get_total_exposure(current_prices)
        
        if total_exposure > portfolio_value * self.max_total_exposure:
            return False
        return True
    
    def check_stop_loss(self, portfolio: Portfolio, symbol: str, current_price: float) -> bool:
        position = portfolio.get_position(symbol)
        if position.quantity == 0:
            return False
        
        unrealized_pnl_pct = (current_price - position.avg_price) / position.avg_price
        
        if position.quantity > 0:
            return unrealized_pnl_pct <= -self.stop_loss_pct
        else:
            return unrealized_pnl_pct >= self.stop_loss_pct
    
    def check_take_profit(self, portfolio: Portfolio, symbol: str, current_price: float) -> bool:
        position = portfolio.get_position(symbol)
        if position.quantity == 0:
            return False
        
        unrealized_pnl_pct = (current_price - position.avg_price) / position.avg_price
        
        if position.quantity > 0:
            return unrealized_pnl_pct >= self.take_profit_pct
        else:
            return unrealized_pnl_pct <= -self.take_profit_pct
    
    def get_risk_metrics(self, portfolio: Portfolio, current_prices: Dict[str, float]) -> dict:
        portfolio_value = portfolio.get_portfolio_value(current_prices)
        total_exposure = portfolio.get_total_exposure(current_prices)
        
        max_position_exposure = 0.0
        max_position_symbol = None
        
        for symbol, position in portfolio.positions.items():
            if position.quantity != 0 and symbol in current_prices:
                exposure = position.get_exposure(current_prices[symbol])
                if exposure > max_position_exposure:
                    max_position_exposure = exposure
                    max_position_symbol = symbol
        
        return {
            'portfolio_value': portfolio_value,
            'total_exposure': total_exposure,
            'exposure_ratio': total_exposure / portfolio_value if portfolio_value > 0 else 0,
            'max_position_exposure': max_position_exposure,
            'max_position_symbol': max_position_symbol,
            'max_position_pct': (max_position_exposure / portfolio_value * 100) if portfolio_value > 0 else 0,
            'cash_pct': (portfolio.cash / portfolio_value * 100) if portfolio_value > 0 else 0,
            'within_exposure_limit': total_exposure <= portfolio_value * self.max_total_exposure
        }
