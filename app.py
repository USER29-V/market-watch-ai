
import streamlit as st
import pandas as pd

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Market Watch AI",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM DARK THEME
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0b1020;
    color: #ffffff;
}

[data-testid="stMetric"] {
    background-color: #172033;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #26334d;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

.stButton button {
    border-radius: 8px;
    font-weight: bold;
}

h1, h2, h3 {
    color: #ffffff;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📈 MARKET WATCH AI")

st.caption(
    "Indian Stock Market | AI Intraday Analysis Dashboard"
)

st.warning(
    "DEMO MODE: Live NSE market data is not connected yet."
)

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("⚙️ Settings")

st.sidebar.info("Market Watch AI v1.0")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Stock Watchlist",
        "Risk Calculator",
        "Trade Signals"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "Educational trading tool"
)

# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.subheader("📊 Market Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "NIFTY 50",
        "Not connected"
    )

    col2.metric(
        "BANK NIFTY",
        "Not connected"
    )

    col3.metric(
        "Market Status",
        "Demo"
    )

    st.divider()

    st.subheader("📌 Today's Watchlist")

    watchlist = pd.DataFrame({
        "Stock": [
            "RELIANCE",
            "HDFCBANK",
            "ICICIBANK",
            "INFY",
            "TCS",
            "SBIN"
        ],
        "Signal": ["WAIT"] * 6,
        "Entry": ["—"] * 6,
        "Stop Loss": ["—"] * 6,
        "Target": ["—"] * 6
    })

    st.dataframe(
        watchlist,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("🤖 AI Market Analysis")

    st.info(
        "Live market analysis will be available "
        "after broker API integration."
    )

# --------------------------------------------------
# STOCK WATCHLIST
# --------------------------------------------------

elif page == "Stock Watchlist":

    st.subheader("📊 Stock Watchlist")

    stocks = [
        "RELIANCE",
        "HDFCBANK",
        "ICICIBANK",
        "INFY",
        "TCS",
        "SBIN",
        "ITC",
        "BHARTIARTL",
        "LT",
        "AXISBANK"
    ]

    selected_stocks = st.multiselect(
        "Select stocks to monitor",
        stocks,
        default=stocks[:5]
    )

    st.write("Selected stocks:")

    for stock in selected_stocks:
        st.write(f"• {stock}")

    st.warning(
        "Stock prices are not connected yet. "
        "This is a watchlist, not a live scanner."
    )

# --------------------------------------------------
# RISK CALCULATOR
# --------------------------------------------------

elif page == "Risk Calculator":

    st.subheader("💰 Trading Risk Calculator")

    capital = st.number_input(
        "Trading Capital (₹)",
        min_value=1000,
        max_value=100000,
        value=1000,
        step=500
    )

    max_risk = capital * 0.01

    risk = st.number_input(
        "Risk per trade (₹)",
        min_value=1.0,
        max_value=float(max_risk),
        value=float(max_risk),
        step=1.0
    )

    entry = st.number_input(
        "Entry Price (₹)",
        min_value=0.0,
        value=200.0,
        step=1.0
    )

    stop = st.number_input(
        "Stop Loss Price (₹)",
        min_value=0.0,
        value=198.0,
        step=1.0
    )

    target = st.number_input(
        "Target Price (₹)",
        min_value=0.0,
        value=204.0,
        step=1.0
    )

    if entry > stop > 0 and target > entry:

        risk_per_share = entry - stop
        reward_per_share = target - entry

        risk_quantity = int(risk / risk_per_share)
        capital_quantity = int(capital / entry)

        quantity = min(
            risk_quantity,
            capital_quantity
        )

        planned_loss = quantity * risk_per_share
        planned_profit = quantity * reward_per_share

        reward_risk = reward_per_share / risk_per_share

        st.divider()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Suggested Quantity",
            quantity
        )

        col2.metric(
            "Planned Loss",
            f"₹{planned_loss:.2f}"
        )

        col3.metric(
            "Potential Profit",
            f"₹{planned_profit:.2f}"
        )

        st.metric(
            "Risk / Reward",
            f"1 : {reward_risk:.2f}"
        )

        if quantity == 0:
            st.warning(
                "No shares fit within your capital and risk limits."
            )

        st.caption(
            "Calculations exclude brokerage, taxes and slippage. "
            "Actual loss may exceed planned loss."
        )

    else:

        st.error(
            "Check your prices. Stop-loss must be below entry "
            "and target must be above entry."
        )

# --------------------------------------------------
# TRADE SIGNALS
# --------------------------------------------------

elif page == "Trade Signals":

    st.subheader("🎯 AI Trade Signals")

    st.info(
        "No live trade signals available yet."
    )

    st.write("Planned signal information:")

    st.write("• Stock name")
    st.write("• Market trend")
    st.write("• Entry price")
    st.write("• Stop-loss")
    st.write("• Target price")
    st.write("• Risk-to-reward ratio")
    st.write("• Suggested quantity")

    st.warning(
        "Signals will only be generated after "
        "reliable market data integration."
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Market Watch AI v1.0 | Built for learning and analysis | "
    "Not investment advice"
)
