import os
import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode
from bot.logging_config import get_logger

logger = get_logger(__name__)

class BinanceFuturesClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self):
        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_API_SECRET")
        if not self.api_key or not self.api_secret:
            raise ValueError("API Credentials missing. Please check your .env file.")

    def _generate_signature(self, query_string):
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def _request(self, method, endpoint, params=None):
        if params is None:
            params = {}
        
        # Binance requires a timestamp in milliseconds
        params['timestamp'] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = self._generate_signature(query_string)
        
        headers = {
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        url = f"{self.BASE_URL}{endpoint}?{query_string}&signature={signature}"
        
        logger.info(f"API Request: {method} {endpoint} | Params: {params}")
        
        try:
            response = requests.request(method, url, headers=headers)
            response.raise_for_status()
            data = response.json()
            logger.info(f"API Response: {data}")
            return data
            
        except requests.exceptions.HTTPError as e:
            try:
                err_msg = e.response.json().get('msg', str(e))
            except ValueError:
                err_msg = e.response.text
            logger.error(f"HTTP Error: {err_msg}")
            raise RuntimeError(f"API Error: {err_msg}")
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network Error: {e}")
            raise RuntimeError(f"Network connectivity issue: {e}")

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None, stop_price: float = None, time_in_force: str = "GTC") -> dict:
            endpoint = "/fapi/v1/order"
            params = {
                "symbol": symbol.upper(),
                "side": side.upper(),
                "type": order_type.upper(),
                "quantity": quantity
            }
            
            # LIMIT and STOP (Stop-Limit) both require a limit price
            if order_type.upper() in ["LIMIT", "STOP"]:
                params["price"] = price
                params["timeInForce"] = time_in_force
                
            # STOP and STOP_MARKET both require a stop (trigger) price
            if order_type.upper() in ["STOP", "STOP_MARKET"]:
                params["stopPrice"] = stop_price
                
            return self._request("POST", endpoint, params)