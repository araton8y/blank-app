import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import time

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

@st.cache_data(ttl=600)
def load_dax_data():
    try:
        import yfinance as yf
    except ImportError:
        st.error("yfinance nicht installiert")
        return pd.DataFrame()
    
    data = []
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for idx, (name, ticker) in enumerate(DAX_STOCKS.items()):
        try:
            status_text.text(f"Lade {name}...")
            
            # Lade Daten
            df = yf.download(ticker, period="5d", progress=False)
            
            if not df.empty and len(df) > 0:
                current = df['Close'].iloc[-1]
                prev = df['Close'].iloc[-2] if len(df) > 1 else current
                change_pct = ((current - prev) / prev * 100) if prev != 0 else 0
                
                # Berechne 52-Wochen High/Low
                df_year = yf.download(ticker, period="1y", progress=False)
                high_52w = df_year['High'].max() if not df_year.empty else current
                low_52w = df_year['Low'].min() if not df_year.empty else current
                
                data.append({
                    'Unternehmen': name,
                    'Ticker': ticker,
                    'Kurs (€)': round(current, 2),
                    'Änderung (%)': round(change_pct, 2),
                    'Volumen': int(df['Volume'].iloc[-1]) if 'Volume' in df.columns else 0,
                    '52W High': round(high_52w, 2),
                    '52W Low': round(low_52w, 2),
                })
        except Exception as e:
            continue
        
        progress_bar.progress((idx + 1) / len(DAX_STOCKS))
        time.sleep(0.1)  # Kurze Pause zwischen Requests
    
    status_text.empty()
    progress_bar.empty()
    return pd.DataFrame(data)

st.write("⏳ Lade DAX 40 Daten...")
df = load_dax_data()

if df.empty:
    st.error("❌ Keine Daten geladen. Versuche später erneut.")
    st.stop()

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

# Formatiere DataFrame für Anzeige
display_df = df_filtered.sort_values('Änderung (%)', ascending=False).copy()
display_df['Änderung (%)'] = display_df['Änderung (%)'].apply(lambda x: f"{'📈' if x > 0 else '📉'} {x:.2f}%")

st.dataframe(
    display_df,
    use_container_width=True,
    height=500
)

st.divider()
st.caption(f"🕐 {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
