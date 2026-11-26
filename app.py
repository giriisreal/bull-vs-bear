import streamlit as st
from market_data import get_market_data
from sec_data import get_filing_excerpts
from agents import run_debate

st.set_page_config(page_title="Bull vs Bear AI Debate", layout="wide")
st.title("Bull vs Bear AI Debate")
st.caption("Two Gemini agents argue using real SEC filings. A third judges. "
           "Educational only, not financial advice.")

ticker = st.text_input("US stock ticker", "AAPL").strip().upper()

if st.button("Start debate"):
    try:
        with st.spinner("Fetching market data..."):
            market, hist = get_market_data(ticker)
        with st.spinner("Reading latest 10-K from SEC EDGAR..."):
            sec = get_filing_excerpts(ticker)
    except Exception as e:
        st.error(f"Data error: {e}")
        st.stop()

    st.subheader(sec["name"])
    st.line_chart(hist)
    with st.expander("Market data used"):
        st.json(market)
    with st.expander(f"10-K filed {sec['date']}"):
        st.write(sec["url"])
        st.text(sec["risks"][:2000])

    with st.spinner("Agents are debating (about 30 seconds)..."):
        try:
            d = run_debate(sec["name"], market, sec)
        except Exception as e:
            st.error(f"Gemini error: {e}")
            st.stop()

    c1, c2 = st.columns(2)
    c1.markdown("### 🐂 Bull")
    c1.write(d["bull1"]); c1.markdown("**Rebuttal**"); c1.write(d["bull2"])
    c2.markdown("### 🐻 Bear")
    c2.write(d["bear1"]); c2.markdown("**Rebuttal**"); c2.write(d["bear2"])

    st.markdown("---")
    st.markdown("### ⚖️ Judge's verdict")
    st.write(d["verdict"])