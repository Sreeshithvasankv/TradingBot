
import argparse
import sys
from bot.orders import execute_order
from bot.validators import validate_symbol
from dotenv import load_dotenv

def main():
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="Binance Futures Testnet Trading Bot")
    parser.add_argument("--symbol", required=True, help="Trading pair symbol (e.g., BTCUSDT)")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL"], type=str.upper, help="Order side (BUY/SELL)")
    parser.add_argument("--type", dest="order_type", required=True, choices=["MARKET", "LIMIT"], type=str.upper, help="Order type")
    parser.add_argument("--qty", required=True, type=float, help="Quantity to trade")
    parser.add_argument("--price", type=float, help="Price (required for LIMIT orders)")
    
    args = parser.parse_args()
    
    try:
        # Validations
        symbol = validate_symbol(args.symbol)
        
        if args.order_type == "LIMIT" and args.price is None:
            parser.error("--price is required when --type is LIMIT")
            
        print("=" * 40)
        print("ORDER REQUEST SUMMARY")
        print(f"Symbol:   {symbol}")
        print(f"Side:     {args.side}")
        print(f"Type:     {args.order_type}")
        print(f"Quantity: {args.qty}")
        if args.price:
            print(f"Price:    {args.price}")
        print("=" * 40)
        
        # Execute Order
        response = execute_order(symbol, args.side, args.order_type, args.qty, args.price)
        
        print("\nORDER RESPONSE DETAILS")
        print(f"Order ID:     {response.get('orderId')}")
        print(f"Status:       {response.get('status')}")
        print(f"Executed Qty: {response.get('executedQty')}")
        if response.get('avgPrice'):
            print(f"Avg Price:    {response.get('avgPrice')}")
            
        print("\n[SUCCESS] Order placed successfully! Check logs for full API payload.")
        
    except Exception as e:
        print(f"\n[FAILURE] Failed to place order: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()