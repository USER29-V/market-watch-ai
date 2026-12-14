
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

IST = ZoneInfo("Asia/Kolkata")

API_BASE_URL = "https://api.groww.in/v1/live-data"

DEFAULT_STOCKS = [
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

INDEX_SYMBOLS = {
    "NIFTY 50": "NSE_NIFTY",
    "BANK NIFTY": "NSE_BANKNIFTY"
}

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


def get_groww_headers():

    token = get_groww_token()

    if not token:
        return None

    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "X-API-VERSION": "1.0"
    }


# --------------------------------------------------
# GROWW LIVE LTP API
# --------------------------------------------------

def get_live_prices(exchange_symbols):

    headers = get_groww_headers()

    if not headers:
        return None, "Groww access token is missing."

    url = f"{API_BASE_URL}/ltp"

    params = {
        "segment": "CASH",
        "exchange_symbols": ",".join(exchange_symbols)
    }

    try:

        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=15
        )

        if response.status_code == 401:
            return None, (
                "401 Unauthorized: Token is missing, invalid "
                "or expired. Generate a fresh Groww access token."
            )

        if response.status_code == 403:
            return None, (
                "403 Forbidden: Groww has refused this request. "
                "Check your API subscription, account permissions "
                "and token validity."
            )

        response.raise_for_status()

        result = response.json()

        if result.get("status") != "SUCCESS":
            error = result.get("error", {})
            return None, error.get(
                "message",
                "Groww API returned an unsuccessful response."
            )

        return result.get("payload", {}), None

    except requests.exceptions.Timeout:
        return None, "Groww API request timed out."

    except requests.exceptions.ConnectionError:
        return None, "Unable to connect to Groww API."

    except requests.exceptions.HTTPError as error:
        return None, f"Groww HTTP error: {error}"

    except Exception as error:
        return None, f"Unexpected error: {error}"


# --------------------------------------------------
# MARKET CLOCK
# --------------------------------------------------

def get_market_status():

    now = datetime.now(IST)
    current_time = now.time()

    if now.weekday() >= 5:
        return "Weekend"

    if time(9, 15) <= current_time <= time(15, 30):
        return "Within trading hours"

    if current_time < time(9, 15):
        return "Market not opened"

    return "Market closed"


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📈 MARKET WATCH AI")

st.caption(
    "Indian Stock Market | Groww Live Data Dashboard"
)

token = get_groww_token()

if token:
    st.success("Groww API token configured.")
else:
    st.error(
        "Groww API token missing. Configure it in "
        "Streamlit App Settings → Secrets."
    )

now = datetime.now(IST)

st.info(
    f"India Time: {now.strftime('%d-%m-%Y %I:%M:%S %p')} "
    f"| Market Status: {get_market_status()}"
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

st.sidebar.caption(
    "Educational trading tool | Data from Groww API"
)

# --------------------------------------------------
# REFRESH MARKET DATA
# --------------------------------------------------

refresh = st.button(
    "🔄 Refresh Market Data",
    use_container_width=True
)

if refresh:
    st.rerun()


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.subheader("📊 Market Overview")

    symbols = list(INDEX_SYMBOLS.values())

    prices, error = get_live_prices(symbols)

    col1, col2, col3 = st.columns(3)

    if prices is not None:

        nifty = prices.get("NSE_NIFTY")
        banknifty = prices.get("NSE_BANKNIFTY")

        col1.metric(
            "NIFTY 50",
            f"₹{nifty:,.2f}" if nifty is not None else "Unavailable"
        )

        col2.metric(
            "BANK NIFTY",
            f"₹{banknifty:,.2f}"
            if banknifty is not None else "Unavailable"
        )

    else:

        col1.metric("NIFTY 50", "Unavailable")
        col2.metric("BANK NIFTY", "Unavailable")

        st.error(error)

    col3.metric(
        "Market Status",
        get_market_status()
    )

    st.divider()

    # ----------------------------------------------
    # WATCHLIST
    # ----------------------------------------------

    st.subheader("📌 Today's Watchlist")

    watch_symbols = [
        f"NSE_{stock}" for stock in DEFAULT_STOCKS
    ]

    watch_prices, watch_error = get_live_prices(
        watch_symbols
    )

    if watch_prices is not None:

        rows = []

        for stock in DEFAULT_STOCKS:

            symbol = f"NSE_{stock}"
            price = watch_prices.get(symbol)

            rows.append({
                "Stock": stock,
                "LTP (₹)": (
                    round(float(price), 2)
                    if price is not None else None
                ),
                "Signal": "WAIT",
                "Entry": "—",
                "Stop Loss": "—",
                "Target": "—"
            })

        watchlist = pd.DataFrame(rows)

        st.dataframe(
            watchlist,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.error(f"Watchlist API error: {watch_error}")

    st.caption(
        "Prices are live API responses when available. "
        "WAIT is a placeholder, not an AI-generated trade signal."
    )

    st.divider()

    # ----------------------------------------------
    # AI MARKET ANALYSIS
    # ----------------------------------------------

    st.subheader("🤖 AI Market Analysis")

    st.info(
        "Live price integration is enabled. "
        "Technical analysis and signal generation "
        "will be added as a separate module."
    )


# --------------------------------------------------
# STOCK WATCHLIST
# --------------------------------------------------

elif page == "Stock Watchlist":

    st.subheader("📊 Stock Watchlist")

    selected_stocks = st.multiselect(
        "Select stocks to monitor",
        DEFAULT_STOCKS,
        default=DEFAULT_STOCKS[:5]
    )

    if st.button("Get Live Prices"):

        if selected_stocks:

            selected_symbols = [
                f"NSE_{stock}" for stock in selected_stocks
            ]

            prices, error = get_live_prices(
                selected_symbols
            )

            if prices is not None:

                rows = []

                for stock in selected_stocks:

                    symbol = f"NSE_{stock}"
                    price = prices.get(symbol)

                    rows.append({
                        "Stock": stock,
                        "LTP (₹)": (
                            round(float(price), 2)
                            if price is not None else None
                        )
                    })

                st.dataframe(
                    pd.DataFrame(rows),
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.error(error)

        else:
            st.warning("Please select at least one stock.")


# --------------------------------------------------
# RISK CALCULATOR
# --------------------------------------------------

elif page == "Risk Calculator":

    st.subheader("💰 Trading Risk Calculator")

    capital = st.number_input(
        "Trading Capital (₹)",
        min_value=1000,
        max_value=100000,
        value=10000,
        step=500
    )

    max_risk = capital * 0.01

    risk = st.number_input(
        "Risk per trade (₹)",
        min_value=1.0,
        max_value=float(max_risk),
        value=min(100.0, float(max_risk)),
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

    st.subheader("🎯 Trade Signals")

    st.info(
        "Automated technical signal generation is not enabled yet."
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
        "No live buy/sell recommendations are generated "
        "by this version."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Market Watch AI v2.0 | Groww Live Data | "
    "Educational tool | Not investment advice"
)
