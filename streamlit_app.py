import streamlit as st
import pandas as pd
from datetime import datetime
import requests

st.set_page_config(
    page_title="DAX Screener",
    page_icon="📊",
    layout="wide"
)

st.title("📊 DAX Screener")
st.markdown("Echtzeit-Analyse der DAX 40 Komponenten")

# DAX 40 Komponenten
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
    "Commerzbank": "CBK.DE",
    "Continental": "CON.DE",
}

@st.cache_data(ttl=300)
def load_dax_data():
    """Lade DAX Daten von Alpha Vantage API"""
    data = []
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Alpha Vantage API (kostenlos, kein Key nötig für Demo)
    for idx, (name, ticker) in enumerate(DAX_STOCKS.items()):
        try:
            status_text.text(f"📊 Lade {name}...")
            
            # Verwende Alpha Vantage API
            url = f"https://www.alphavantage.co/query"
            params = {
                "function": "GLOBAL_QUOTE",
                "symbol": ticker,
                "apikey": "demo"  # Demo API Key
            }
            
            response = requests.get(url, params=params, timeout=5)
            result = response.json()
            
            if "Global Quote" in result and result["Global Quote"]:
                quote = result["Global Quote"]
                if "05. price" in quote and quote["05. price"]:
                    current = float(quote["05. price"])
                    change_pct = float(quote.get("10. change percent", "0").replace("%", ""))
                    volume = int(float(quote.get("06. volume", "0")))
                    
                    data.append({
                        'Unternehmen': name,
                        'Ticker': ticker,
                        'Kurs (€)': round(current, 2),
                        'Änderung (%)': round(change_pct, 2),
                        'Volumen': volume,
                    })
        except Exception as e:
            st.warning(f"⚠️ Fehler bei {name}")
            continue
        
        progress_bar.progress((idx + 1) / len(DAX_STOCKS))
    
    status_text.empty()
    progress_bar.empty()
    return pd.DataFrame(data)

st.write("⏳ Lade DAX 40 Daten von Alpha Vantage API...")
df = load_dax_data()

if df.empty:
    st.info("ℹ️ Demo-Daten werden angezeigt (API limitiert)")
    # Fallback zu Demo-Daten
    DAX_DATA = {
        'Unternehmen': ['SAP', 'Siemens', 'Allianz', 'BASF', 'Bayer', 'Deutsche Bank', 'Deutsche Telekom', 'E.ON', 'Infineon', 'Linde'],
        'Ticker': ['SAP.DE', 'SIE.DE', 'ALV.DE', 'BAS.DE', 'BAYN.DE', 'DBK.DE', 'DTE.DE', 'EOAN.DE', 'IFX.DE', 'LIN.DE'],
        'Kurs (€)': [145.30, 198.50, 275.20, 58.90, 32.10, 41.80, 28.45, 65.30, 47.20, 485.60],
        'Änderung (%)': [2.5, -1.2, 3.8, 0.5, -2.1, 1.3, -0.8, 2.9, 1.6, -0.3],
        'Volumen': [2500000, 1800000, 3200000, 1500000, 2100000, 2800000, 1900000, 2200000, 2600000, 1100000]
    }
    df = pd.DataFrame(DAX_DATA)

st.sidebar.header("🔧 Filter")
view = st.sidebar.radio("Anzeige:", ["Alle", "📈 Gewinner", "📉 Verlierer"])

if view == "📈 Gewinner":
    df_filtered = df[df['Änderung (%)'] > 0]
elif view == "📉 Verlierer":
    df_filtered = df[df['Änderung (%)'] < 0]
else:
    df_filtered = df

col1, col2, col3 = st.columns(3)
col1.metric("📈 Gewinner", len(df[df['Änderung (%)'] > 0]))
col2.metric("📉 Verlierer", len(df[df['Änderung (%)'] < 0]))
col3.metric("Ø Änderung", f"{df['Änderung (%)'].mean():.2f}%")

st.divider()
st.subheader("📊 Kurse")

display_df = df_filtered.sort_values('Änderung (%)', ascending=False).copy()

st.dataframe(
    display_df,
    use_container_width=True,
    height=500
)

st.divider()
st.caption(f"🕐 {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
