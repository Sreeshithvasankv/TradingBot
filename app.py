import streamlit as st
import os
from dotenv import load_dotenv

from bot.orders import execute_order
from bot.validators import validate_symbol

# Load environment variables
load_dotenv()

# Page Configuration
st.set_page_config(page_title="Binance Testnet Bot", page_icon="📈", layout="centered")

st.title("📈 Binance Futures Bot (Testnet)")
st.markdown("A lightweight UI for placing testnet orders.")

# Check for API Keys
if not os.getenv("BINANCE_API_KEY"):
    st.error("⚠️ API Keys not found. Please ensure your .env file is set up correctly.")
    st.stop()

# --- INTERACTIVE FORM ---
with st.form("order_form"):
    st.subheader("Order Details")
    
    symbol = st.text_input("Trading Symbol", value="BTCUSDT", help="e.g., BTCUSDT, ETHUSDT")
    
    col1, col2 = st.columns(2)
    with col1:
        side = st.selectbox("Action (Side)", ["BUY", "SELL"])
    with col2:
        order_type = st.selectbox("Order Type", ["MARKET", "LIMIT", "STOP", "STOP_MARKET"])
    
    qty = st.number_input("Quantity", min_value=0.001, value=0.01, step=0.001, format="%f")
    
    st.markdown("---")
    st.subheader("Pricing Parameters")
    st.caption("Fill these out based on your selected Order Type above.")
    
    p_col1, p_col2 = st.columns(2)
    with p_col1:
        price = st.number_input("Limit Price", min_value=0.0, value=0.0, step=10.0, help="Required for LIMIT and STOP (Stop-Limit) orders.")
    with p_col2:
        stop_price = st.number_input("Stop Price", min_value=0.0, value=0.0, step=10.0, help="Required for STOP and STOP_MARKET orders.")
        
    submit = st.form_submit_button("Submit Order to Binance", type="primary", use_container_width=True)

# --- VALIDATION & EXECUTION LOGIC ---
if submit:
    try:
        # UX Validations
        if order_type in ["LIMIT", "STOP"] and price <= 0:
            st.error("❌ A valid Limit Price (greater than 0) is required for LIMIT and STOP orders.")
        elif order_type in ["STOP", "STOP_MARKET"] and stop_price <= 0:
            st.error("❌ A valid Stop Price (greater than 0) is required for STOP and STOP_MARKET orders.")
        else:
            # Clean symbol via our validator
            clean_symbol = validate_symbol(symbol)
            
            # Formatting parameters dynamically based on UI inputs
            p = price if price > 0 else None
            sp = stop_price if stop_price > 0 else None
            
            with st.spinner("Communicating with Binance Testnet..."):
                response = execute_order(clean_symbol, side, order_type, qty, price=p, stop_price=sp)
            
            # Success UX
            st.success("✅ Order successfully placed!")
            
            # Displaying order results in a neat metrics layout
            st.subheader("Order Summary")
            m_col1, m_col2, m_col3 = st.columns(3)
            m_col1.metric("Status", response.get("status"))
            m_col2.metric("Order ID", response.get("orderId"))
            m_col3.metric("Executed Qty", response.get("executedQty"))
            
            with st.expander("View Full API Response"):
                st.json(response)
                
    except Exception as e:
        st.error(f"⚠️ Order Failed: {str(e)}")