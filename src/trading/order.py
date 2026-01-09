from enum import Enum
from datetime import datetime
from typing import Optional


class OrderType(Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP = "STOP"
    STOP_LIMIT = "STOP_LIMIT"


class OrderSide(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(Enum):
    PENDING = "PENDING"
    FILLED = "FILLED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


class Order:
    
    _id_counter = 0
    
    def __init__(
        self,
        symbol: str,
        side: OrderSide,
        quantity: float,
        order_type: OrderType = OrderType.MARKET,
        price: Optional[float] = None,
        stop_price: Optional[float] = None
    ):
        Order._id_counter += 1
        self.order_id = Order._id_counter
        self.symbol = symbol
        self.side = side
        self.quantity = quantity
        self.order_type = order_type
        self.price = price
        self.stop_price = stop_price
        self.status = OrderStatus.PENDING
        self.filled_quantity = 0.0
        self.filled_price = 0.0
        self.created_at = datetime.now()
        self.filled_at: Optional[datetime] = None
        
    def fill(self, quantity: float, price: float):
        self.filled_quantity += quantity
        
        total_value = self.filled_price * (self.filled_quantity - quantity) + price * quantity
        self.filled_price = total_value / self.filled_quantity
        
        if self.filled_quantity >= self.quantity:
            self.status = OrderStatus.FILLED
            self.filled_at = datetime.now()
        else:
            self.status = OrderStatus.PARTIALLY_FILLED
    
    def cancel(self):
        if self.status == OrderStatus.PENDING:
            self.status = OrderStatus.CANCELLED
    
    def __repr__(self):
        return (f"Order(id={self.order_id}, {self.side.value} {self.quantity} {self.symbol} "
                f"@ {self.order_type.value}, status={self.status.value})")
