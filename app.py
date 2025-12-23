import streamlit as st
import pandas as pd

# Sayfa ayarı
st.set_page_config(
    page_title="Roblox Gelir Hesaplayıcı",
    layout="wide"
)

# --- Sabitler (gerçeğe en yakın) ---
DEVEX_RATE = 350 / 100000  # 1 Robux = 0.0035 USD
ROBLOX_CUT = 0.30
USD_TO_TRY = 40.97

# Başlık
st.markdown(
    "<h1 style='text-align:center; color:#ff4757;'>🎮 Roblox Aktif Oyuncu Gelir Hesaplayıcı</h1>",
    unsafe_allow_html=True
)
st.caption("Bu araç Roblox oyunları için yaklaşık ve gerçekçi gelir tahmini yapar.")
st.markdown("---")

# --- Girdi Alanları ---
col1, col2, col3 = st.columns(3)

with col1:
    avg_ccu = st.number_input(
        "Ortalama Aktif Oyuncu (CCU)",
        min_value=0,
        value=250
    )

with col2:
    avg_session = st.number_input(
        "Ortalama Oyun Süresi (dakika)",
        min_value=1,
        value=10
    )

with col3:
    days = st.number_input(
        "Hesaplanacak Gün",
        min_value=1,
        value=30
    )

st.subheader("💰 Monetizasyon Ayarları")

col4, col5, col6 = st.columns(3)

with col4:
    paying_rate = st.slider(
        "Ödeme Yapan Oyuncu Oranı (%)",
        0.5, 5.0, 2.0
    ) / 100

with col5:
    avg_spend = st.number_input(
        "Ödeme Yapan Oyuncu Başına Harcama (Robux)",
        min_value=10,
        value=120
    )

with col6:
    gamepass_multiplier = st.slider(
        "Gamepass / Dev Product Etkisi",
        0.5, 2.0, 1.0
    )

st.markdown("---")

# --- Hesaplama ---
if st.button("📊 Roblox Gelirini Hesapla"):
    daily_players = int(avg_ccu * (1440 / avg_session))
    paying_players = int(daily_players * paying_rate)

    daily_robux = paying_players * avg_spend * gamepass_multiplier
    monthly_robux = daily_robux * days

    net_robux = monthly_robux * (1 - ROBLOX_CUT)

    usd_income = net_robux * DEVEX_RATE
    try_income = usd_income * USD_TO_TRY

    df = pd.DataFrame({
        "Metrik": [
            "Günlük Oyuncu",
            "Ödeme Yapan Oyuncu",
            "Aylık Brüt Robux",
            "Net Robux (Kesinti Sonrası)",
            "USD Gelir",
            "TL Gelir"
        ],
        "Değer": [
            f"{daily_players:,}".replace(",", "."),
            f"{paying_players:,}".replace(",", "."),
            f"{monthly_robux:,.0f}".replace(",", "."),
            f"{net_robux:,.0f}".replace(",", "."),
            f"${usd_income:,.2f}",
            f"₺{try_income:,.2f}"
        ]
    })

    st.dataframe(df, use_container_width=True)

    st.success(
        f"🎯 Tahmini Aylık Kazanç: ₺{try_income:,.2f}  (~ ${usd_income:,.2f})"
    )

    chart_df = pd.DataFrame({
        "Robux": [monthly_robux, net_robux]
    }, index=["Brüt Robux", "Net Robux"])

    st.bar_chart(chart_df)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "📥 CSV indir",
        csv,
        "roblox_geliri.csv",
        "text/csv"
    )

st.markdown("---")
st.caption(
    "Not: Bu hesaplama simülasyondur. Gerçek gelir oyun türü, retention ve fiyatlandırmaya göre değişir."
)
