import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="DAX Screener",
    page_icon="📊",
    layout="wide"
)

st.title("📊 DAX Screener")
st.markdown("Echtzeit-Analyse der DAX-Komponenten")

# Demo-Daten (ohne externe Dependencies)
DAX_DATA = {
    'Unternehmen': ['SAP', 'Siemens', 'Allianz', 'BASF', 'Bayer', 'Deutsche Bank', 'Deutsche Telekom', 'E.ON', 'Infineon', 'Linde', 'Merck', 'Münchener Rück', 'Puma', 'RWE', 'Sartorius', 'Siemens Energy', 'Vonovia', 'Volkswagen'],
    'Ticker': ['SAP.DE', 'SIE.DE', 'ALV.DE', 'BAS.DE', 'BAYN.DE', 'DBK.DE', 'DTE.DE', 'EOAN.DE', 'IFX.DE', 'LIN.DE', 'MRK.DE', 'MUV2.DE', 'PUM.DE', 'RWE.DE', 'SRT.DE', 'ENR.DE', 'VNA.DE', 'VOW.DE'],
    'Kurs (€)': [145.30, 198.50, 275.20, 58.90, 32.10, 41.80, 28.45, 65.30, 47.20, 485.60, 178.90, 298.20, 82.50, 48.10, 425.80, 32.90, 52.40, 195.30],
    'Änderung (%)': [2.5, -1.2, 3.8, 0.5, -2.1, 1.3, -0.8, 2.9, 1.6, -0.3, 3.2, 1.1, -1.5, 2.4, 0.9, -3.2, 1.8, 2.1],
    'Volumen': [2500000, 1800000, 3200000, 1500000, 2100000, 2800000, 1900000, 2200000, 2600000, 1100000, 1400000, 900000, 1600000, 2300000, 800000, 1700000, 2000000, 2400000]
}

df = pd.DataFrame(DAX_DATA)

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
