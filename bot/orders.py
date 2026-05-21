from typing import Optional
from bot.client import BinanceFuturesClient

def execute_order(symbol: str, side: str, order_type: str, quantity: float, price: Optional[float] = None, stop_price: Optional[float] = None) -> dict:
    """
    Executes an order via the Binance Futures Client.
    """
    client = BinanceFuturesClient()
    return client.place_order(
        symbol=symbol, 
        side=side, 
        order_type=order_type, 
        quantity=quantity, 
        price=price,
        stop_price=stop_price  # <--- This is the missing piece!
    )