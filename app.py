import streamlit as st
import pandas as pd

# ---------------- CONFIG ----------------
st.set_page_config(
    page_title="Roblox Gelir Dashboard",
    layout="wide"
)

DEVEX_RATE = 350 / 100000
ROBLOX_CUT = 0.30
USD_TO_TRY = 40.97

# ---------------- HEADER ----------------
st.markdown(
    "<h1 style='text-align:center; color:#ff4757;'>🎮 Roblox Gelir Simülasyonu (Pro)</h1>",
    unsafe_allow_html=True
)
st.caption("Aktif oyuncu, retention ve monetizasyon bazlı GERÇEKÇİ gelir tahmini")
st.markdown("---")

# ---------------- PRESETS ----------------
st.subheader("⚡ Oyun Presetleri")

p1, p2, p3 = st.columns(3)

if p1.button("💩 Poop Arena"):
    st.session_state.update({
        "ccu": 200, "session": 8, "pay": 0.015,
        "spend": 80, "multi": 1.0, "d1": 35, "d7": 10
    })

if p2.button("🏗 Simulator"):
    st.session_state.update({
        "ccu": 500, "session": 18, "pay": 0.03,
        "spend": 180, "multi": 1.4, "d1": 45, "d7": 20
    })

if p3.button("⚔ PvP Arena"):
    st.session_state.update({
        "ccu": 350, "session": 12, "pay": 0.025,
        "spend": 150, "multi": 1.2, "d1": 40, "d7": 15
    })

st.markdown("---")

# ---------------- INPUTS ----------------
col1, col2, col3 = st.columns(3)

avg_ccu = col1.number_input(
    "👥 Ortalama CCU",
    value=st.session_state.get("ccu", 250)
)

avg_session = col2.number_input(
    "⏱ Ortalama Oyun Süresi (dk)",
    value=st.session_state.get("session", 10)
)

days = col3.number_input("📅 Gün", value=30)

st.subheader("💰 Monetizasyon")

col4, col5, col6 = st.columns(3)

paying_rate = col4.slider(
    "Ödeme Oranı (%)",
    0.5, 5.0,
    st.session_state.get("pay", 2.0)
) / 100

avg_spend = col5.number_input(
    "Ödeyen Başına Robux",
    value=st.session_state.get("spend", 120)
)

gamepass_multiplier = col6.slider(
    "Gamepass Etkisi",
    0.5, 2.0,
    st.session_state.get("multi", 1.0)
)

st.subheader("🔁 Retention")

col7, col8 = st.columns(2)

d1 = col7.slider("D1 Retention (%)", 10, 70, st.session_state.get("d1", 40))
d7 = col8.slider("D7 Retention (%)", 5, 40, st.session_state.get("d7", 15))

st.markdown("---")

# ---------------- CALC ----------------
if st.button("📊 HESAPLA"):
    daily_players = int(avg_ccu * (1440 / avg_session))
    retained_players = daily_players * (d1 / 100) * (d7 / 100)

    paying_players = retained_players * paying_rate

    daily_robux = paying_players * avg_spend * gamepass_multiplier
    monthly_robux = daily_robux * days
    net_robux = monthly_robux * (1 - ROBLOX_CUT)

    usd_income = net_robux * DEVEX_RATE
    try_income = usd_income * USD_TO_TRY

    # ---------------- METRICS ----------------
    m1, m2, m3, m4 = st.columns(4)

    m1.metric("👥 Günlük Oyuncu", f"{int(daily_players):,}".replace(",", "."))
    m2.metric("💳 Ödeyen Oyuncu", f"{int(paying_players):,}".replace(",", "."))
    m3.metric("🎮 Net Robux", f"{int(net_robux):,}".replace(",", "."))
    m4.metric("💰 Aylık TL", f"₺{try_income:,.0f}")

    st.markdown("---")

    # ---------------- TABLE ----------------
    df = pd.DataFrame({
        "Metrik": [
            "Günlük Oyuncu",
            "Retention Sonrası Oyuncu",
            "Ödeyen Oyuncu",
            "Brüt Robux",
            "Net Robux",
            "USD Gelir",
            "TL Gelir"
        ],
        "Değer": [
            daily_players,
            int(retained_players),
            int(paying_players),
            int(monthly_robux),
            int(net_robux),
            f"${usd_income:,.2f}",
            f"₺{try_income:,.2f}"
        ]
    })

    st.dataframe(df, use_container_width=True)

    # ---------------- CHARTS ----------------
    st.subheader("📈 Gelir Dağılımı")

    chart_df = pd.DataFrame({
        "Robux": [
            monthly_robux * ROBLOX_CUT,
            net_robux
        ]
    }, index=["Roblox Kesintisi", "Sana Kalan"])

    st.bar_chart(chart_df)

    # ---------------- CSV ----------------
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("📥 CSV indir", csv, "roblox_full_gelir.csv")

    # ---------------- INFO ----------------
    st.info("""
    🔎 **Gerçekçilik Notları**
    - Ortalama ödeme oranı: %1.5 – %3
    - Roblox kesintisi: %30
    - DevEx: 100.000 Robux ≈ 350$
    - Retention, gelirde EN KRİTİK faktördür
    """)

st.markdown("---")
st.caption("Bu araç simülasyondur. Gerçek gelir oyun tasarımı ve pazarlamaya bağlıdır.")
