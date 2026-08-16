import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="DAX Screener",
    page_icon="📊",
    layout="wide"
)

st.title("📊 DAX Screener")
st.markdown("Echtzeit-Analyse der DAX-Komponenten")

DAX_STOCKS = {
    "SAP": "SAP.DE",
    "Siemens": "SIE.DE",
    "Allianz": "ALV.DE",
    "BASF": "BAS.DE",
    "Bayer": "BAYN.DE",
    "Deutsche Bank": "DBK.DE",
    "Deutsche Telekom": "DTE.DE",
    "E.ON": "EOAN.DE",
    "Infineon": "IFX.DE",
    "Linde": "LIN.DE",
    "Merck": "MRK.DE",
    "Münchener Rück": "MUV2.DE",
    "Puma": "PUM.DE",
    "RWE": "RWE.DE",
    "Sartorius": "SRT.DE",
    "Siemens Energy": "ENR.DE",
    "Vonovia": "VNA.DE",
    "Volkswagen": "VOW.DE",
}

@st.cache_data(ttl=300)
def load_dax_data():
    data = []
    progress = st.progress(0)
    
    for idx, (name, ticker) in enumerate(DAX_STOCKS.items()):
        try:
            df = yf.download(ticker, period="1mo", progress=False)
            if not df.empty:
                current = df['Close'].iloc[-1]
                prev = df['Close'].iloc[-2] if len(df) > 1 else current
                change = ((current - prev) / prev * 100) if prev != 0 else 0
                
                data.append({
                    'Unternehmen': name,
                    'Ticker': ticker,
                    'Kurs (€)': round(current, 2),
                    'Änderung (%)': round(change, 2),
                    'Volumen': int(df['Volume'].iloc[-1]),
                })
        except:
            pass
        
        progress.progress((idx + 1) / len(DAX_STOCKS))
    
    return pd.DataFrame(data)

st.write("⏳ Lade DAX-Daten...")
df = load_dax_data()

if df.empty:
    st.error("❌ Keine Daten geladen")
    st.stop()

st.sidebar.header("🔧 Filter")
view = st.sidebar.radio("Anzeige:", ["Alle", "📈 Gewinner", "📉 Verlierer"])

if view == "📈 Gewinner":
    df = df[df['Änderung (%)'] > 0]
elif view == "📉 Verlierer":
    df = df[df['Änderung (%)'] < 0]

col1, col2, col3 = st.columns(3)
col1.metric("📈 Gewinner", len(df[df['Änderung (%)'] > 0]))
col2.metric("📉 Verlierer", len(df[df['Änderung (%)'] < 0]))
col3.metric("Ø Änderung", f"{df['Änderung (%)'].mean():.2f}%")

st.divider()
st.subheader("📊 Kurse")
st.dataframe(
    df.sort_values('Änderung (%)', ascending=False),
    use_container_width=True,
    height=500
)

st.divider()
st.caption(f"🕐 {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
