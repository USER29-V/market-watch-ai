
import streamlit as st
import pandas as pd
import requests

from datetime import datetime, time
from zoneinfo import ZoneInfo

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
# CONFIGURATION
# --------------------------------------------------

GROWW_BASE_URL = "https://api.groww.in/v1"
HEADERS_VERSION = "1.0"

DEFAULT_STOCKS = [
    "RELIANCE",
    "HDFCBANK",
    "ICICIBANK",
    "INFY",
    "TCS",
    "SBIN"
]

ALL_STOCKS = [
    "RELIANCE", "HDFCBANK", "ICICIBANK", "INFY",
    "TCS", "SBIN", "ITC", "BHARTIARTL",
    "LT", "AXISBANK"
]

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
# GROWW AUTHENTICATION
# --------------------------------------------------

def get_groww_token():
    try:
        return st.secrets["GROWW_ACCESS_TOKEN"]
    except Exception:
        return None


# --------------------------------------------------
# GROWW API REQUEST
# --------------------------------------------------

def groww_get(endpoint, params, token):

    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {token}",
        "X-API-VERSION": HEADERS_VERSION
    }

    response = requests.get(
        f"{GROWW_BASE_URL}/{endpoint}",
        headers=headers,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    result = response.json()

    if result.get("status") == "FAILURE":
        error = result.get("error", {})
        raise Exception(
            error.get("message", "Groww API request failed")
        )

    return result.get("payload", {})


# --------------------------------------------------
# FETCH INDEX QUOTES
# --------------------------------------------------

def get_index_quote(symbol, token):

    params = {
        "exchange": "NSE",
        "segment": "CASH",
        "trading_symbol": symbol
    }

    return groww_get(
        "live-data/quote",
        params,
        token
    )


# --------------------------------------------------
# FETCH MULTIPLE STOCK PRICES
# --------------------------------------------------

def get_stock_prices(stocks, token):

    if not stocks:
        return {}

    exchange_symbols = ",".join(
        [f"NSE_{stock}" for stock in stocks]
    )

    params = {
        "segment": "CASH",
        "exchange_symbols": exchange_symbols
    }

    return groww_get(
        "live-data/ltp",
        params,
        token
    )


# --------------------------------------------------
# MARKET CLOCK
# --------------------------------------------------

def get_market_clock():

    now = datetime.now(
        ZoneInfo("Asia/Kolkata")
    )

    current_time = now.time()

    market_hours = (
        now.weekday() < 5
        and time(9, 15) <= current_time <= time(15, 30)
    )

    return now, market_hours


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📈 MARKET WATCH AI")

st.caption(
    "Indian Stock Market | Groww Live Data Dashboard"
)

token = get_groww_token()

now, market_hours = get_market_clock()

if token:
    st.success("Groww API token configured")
else:
    st.error(
        "Groww token not found. Check Streamlit Settings → Secrets."
    )

if market_hours:
    st.info(
        "Within NSE regular trading hours (clock-based check; "
        "does not account for exchange holidays)."
    )
else:
    st.info(
        "Outside NSE regular trading hours or an exchange holiday."
    )

st.caption(
    f"India time: {now.strftime('%d-%m-%Y %I:%M:%S %p')}"
)

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("⚙️ Settings")

st.sidebar.info("Market Watch AI v2.0")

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

st.sidebar.caption("Educational trading tool")

st.sidebar.caption(
    "Groww integration: Market data only"
)

# --------------------------------------------------
# REFRESH CONTROL
# --------------------------------------------------

refresh = st.button(
    "🔄 Refresh Market Data",
    use_container_width=True
)

# --------------------------------------------------
# FETCH MARKET DATA
# --------------------------------------------------

@st.cache_data(ttl=15, show_spinner=False)
def cached_stock_prices(stocks, token):

    return get_stock_prices(
        list(stocks),
        token
    )


def load_stock_prices(stocks):

    if not token:
        return None, "Groww token is missing."

    try:
        prices = cached_stock_prices(
            tuple(stocks),
            token
        )
        return prices, None

    except requests.exceptions.HTTPError as error:

        if error.response is not None:
            if error.response.status_code == 401:
                return None, (
                    "Groww token is invalid or expired. "
                    "Generate a fresh access token."
                )

        return None, f"Groww API HTTP error: {error}"

    except Exception as error:
        return None, str(error)


def load_index(symbol):

    if not token:
        return None, "Groww token is missing."

    try:
        return get_index_quote(symbol, token), None

    except requests.exceptions.HTTPError as error:

        if error.response is not None:
            if error.response.status_code == 401:
                return None, "Groww access token expired."

        return None, str(error)

    except Exception as error:
        return None, str(error)


if refresh:
    st.cache_data.clear()

# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.subheader("📊 Market Overview")

    col1, col2, col3 = st.columns(3)

    nifty = None
    banknifty = None
    index_errors = []

    if token:

        with st.spinner("Fetching index data from Groww..."):

            nifty, nifty_error = load_index("NIFTY")

            banknifty, bank_error = load_index("BANKNIFTY")

            if nifty_error:
                index_errors.append(
                    f"NIFTY: {nifty_error}"
                )

            if bank_error:
                index_errors.append(
                    f"BANK NIFTY: {bank_error}"
                )

    if nifty:
        col1.metric(
            "NIFTY 50",
            f"₹{nifty.get('last_price', 0):,.2f}",
            f"{nifty.get('day_change_perc', 0):.2f}%"
        )
    else:
        col1.metric("NIFTY 50", "Unavailable")

    if banknifty:
        col2.metric(
            "BANK NIFTY",
            f"₹{banknifty.get('last_price', 0):,.2f}",
            f"{banknifty.get('day_change_perc', 0):.2f}%"
        )
    else:
        col2.metric("BANK NIFTY", "Unavailable")

    col3.metric(
        "Market Clock",
        "Within hours" if market_hours else "Outside hours"
    )

    for error in index_errors:
        st.warning(error)

    st.divider()

    st.subheader("📌 Today's Watchlist")

    stock_data, stock_error = load_stock_prices(
        DEFAULT_STOCKS
    )

    if stock_data is not None:

        rows = []

        for stock in DEFAULT_STOCKS:

            price = stock_data.get(
                f"NSE_{stock}"
            )

            rows.append({
                "Stock": stock,
                "Last Traded Price": (
                    f"₹{float(price):,.2f}"
                    if price is not None else "Unavailable"
                ),
                "Signal": "WAIT"
            })

        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )

        st.success("Stock prices fetched from Groww.")

    else:

        st.warning(stock_error)

        st.dataframe(
            pd.DataFrame({
                "Stock": DEFAULT_STOCKS,
                "Last Traded Price": ["—"] * len(DEFAULT_STOCKS),
                "Signal": ["WAIT"] * len(DEFAULT_STOCKS)
            }),
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    st.subheader("🤖 AI Market Analysis")

    st.info(
        "Live prices are connected through Groww. "
        "Technical analysis and validated trade setups "
        "will be added as a separate development step."
    )

# --------------------------------------------------
# STOCK WATCHLIST
# --------------------------------------------------

elif page == "Stock Watchlist":

    st.subheader("📊 Stock Watchlist")

    selected_stocks = st.multiselect(
        "Select stocks to monitor",
        ALL_STOCKS,
        default=DEFAULT_STOCKS
    )

    if st.button("Fetch Selected Stock Prices"):

        st.cache_data.clear()

        prices, error = load_stock_prices(
            selected_stocks
        )

        if error:
            st.error(error)

        elif prices is not None:

            rows = []

            for stock in selected_stocks:

                price = prices.get(
                    f"NSE_{stock}"
                )

                rows.append({
                    "Stock": stock,
                    "Last Traded Price": (
                        f"₹{float(price):,.2f}"
                        if price is not None else "Unavailable"
                    )
                })

            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True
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
        value=5000,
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
            "Stop-loss must be below entry and target "
            "must be above entry."
        )

# --------------------------------------------------
# TRADE SIGNALS
# --------------------------------------------------

elif page == "Trade Signals":

    st.subheader("🎯 AI Trade Signals")

    st.info(
        "Live price data is available separately. "
        "Validated technical signals have not been implemented yet."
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
        "No automatic trading or order placement is enabled."
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Market Watch AI v2.0 | Groww Market Data Integration | "
    "Educational tool – Not investment advice"
)
