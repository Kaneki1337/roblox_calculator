import streamlit as st
import pandas as pd

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="Roblox Gelir Dashboard",
    layout="wide"
)

DEVEX_RATE = 350 / 100000     # 1 Robux ≈ 0.0035 $
ROBLOX_CUT = 0.30
USD_TO_TRY = 40.97

# --------------------------------------------------
# HEADER
# --------------------------------------------------
st.markdown(
    "<h1 style='text-align:center; color:#ff4757;'>🎮 Roblox Oyun Gelir Hesaplayıcı</h1>",
    unsafe_allow_html=True
)
st.caption("Aktif oyuncu sayısına göre GERÇEĞE YAKIN aylık gelir tahmini")
st.markdown("---")

# --------------------------------------------------
# PRESETS
# --------------------------------------------------
st.subheader("⚡ Hazır Oyun Tipleri (Tek Tık)")

p1, p2, p3 = st.columns(3)

if p1.button("💩 Basit Arena"):
    st.session_state.update({
        "ccu": 200, "session": 8,
        "pay": 1.5, "spend": 80,
        "multi": 1.0, "mode": "Basit"
    })

if p2.button("🏗 Simulator"):
    st.session_state.update({
        "ccu": 500, "session": 18,
        "pay": 3.0, "spend": 180,
        "multi": 1.4, "mode": "Basit"
    })

if p3.button("⚔ PvP Arena"):
    st.session_state.update({
        "ccu": 350, "session": 12,
        "pay": 2.5, "spend": 150,
        "multi": 1.2, "mode": "Basit"
    })

st.markdown("---")

# --------------------------------------------------
# BASIC INPUTS
# --------------------------------------------------
st.subheader("🎮 Oyuncu Bilgileri")

c1, c2, c3 = st.columns(3)

avg_ccu = c1.number_input(
    "👥 Ortalama Aktif Oyuncu (CCU)",
    value=st.session_state.get("ccu", 250),
    help="Aynı anda oyunda bulunan ortalama oyuncu sayısı"
)

avg_session = c2.number_input(
    "⏱ Ortalama Oyun Süresi (dakika)",
    value=st.session_state.get("session", 10),
    help="Oyuncuların tek oturumda oyunda kalma süresi"
)

days = c3.number_input(
    "📅 Hesaplanacak Gün",
    value=30
)

# --------------------------------------------------
# MONETIZATION
# --------------------------------------------------
st.subheader("💰 Para Kazanma Ayarları")

m1, m2, m3 = st.columns(3)

paying_rate = m1.slider(
    "💳 Ödeme Yapan Oyuncu Oranı (%)",
    0.5, 5.0,
    st.session_state.get("pay", 2.0),
    help="Oyuncuların yüzde kaçı Robux harcıyor?"
)

avg_spend = m2.number_input(
    "🪙 Ödeyen Oyuncu Başına Harcama (Robux)",
    value=st.session_state.get("spend", 120),
    help="Para harcayan bir oyuncunun ortalama harcaması"
)

gamepass_multiplier = m3.slider(
    "🎟 Gamepass / Ürün Etkisi",
    0.5, 2.0,
    st.session_state.get("multi", 1.0),
    help="Gamepass ve ürünlerin geliri ne kadar artırdığı"
)

st.markdown("---")

# --------------------------------------------------
# MODE SELECTION
# --------------------------------------------------
st.subheader("🧠 Hesaplama Modu")

mode = st.radio(
    "Mod Seç",
    ["Basit (Önerilen)", "Gelişmiş (Retention Ayarlı)"],
    index=0
)

# Basit mod retention
if mode == "Basit (Önerilen)":
    st.info(
        "Basit modda, oyuncuların oyuna geri gelme oranı otomatik olarak "
        "**ortalama Roblox oyunlarına göre** hesaplanır."
    )
    d1 = 40
    d7 = 15

# Gelişmiş mod
else:
    st.warning("Bu mod daha teknik. Ne yaptığını biliyorsan kullan.")
    r1, r2 = st.columns(2)

    d1 = r1.slider(
        "🔁 1 Gün Sonra Geri Gelen Oyuncu (%)",
        10, 70, 40,
        help="Oyuna girenlerin ertesi gün tekrar gelme oranı"
    )

    d7 = r2.slider(
        "🔁 7 Gün Sonra Hâlâ Oynayan Oyuncu (%)",
        5, 40, 15,
        help="1 hafta sonra hâlâ oyunda olanlar"
    )

st.markdown("---")

# --------------------------------------------------
# CALCULATION
# --------------------------------------------------
if st.button("📊 GELİRİ HESAPLA"):
    daily_players = int(avg_ccu * (1440 / avg_session))
    retained_players = daily_players * (d1 / 100) * (d7 / 100)
    paying_players = retained_players * (paying_rate / 100)

    daily_robux = paying_players * avg_spend * gamepass_multiplier
    monthly_robux = daily_robux * days
    net_robux = monthly_robux * (1 - ROBLOX_CUT)

    usd_income = net_robux * DEVEX_RATE
    try_income = usd_income * USD_TO_TRY

    # --------------------------------------------------
    # METRICS
    # --------------------------------------------------
    k1, k2, k3, k4 = st.columns(4)

    k1.metric("👥 Günlük Oyuncu", f"{int(daily_players):,}".replace(",", "."))
    k2.metric("💳 Ödeyen Oyuncu", f"{int(paying_players):,}".replace(",", "."))
    k3.metric("🎮 Net Robux", f"{int(net_robux):,}".replace(",", "."))
    k4.metric("💰 Aylık Gelir (₺)", f"₺{try_income:,.0f}")

    st.markdown("---")

    # --------------------------------------------------
    # TABLE
    # --------------------------------------------------
    df = pd.DataFrame({
        "Açıklama": [
            "Günlük Oyuncu",
            "Oyunda Kalan Oyuncu",
            "Para Harcayan Oyuncu",
            "Aylık Brüt Robux",
            "Aylık Net Robux",
            "USD Gelir",
            "TL Gelir"
        ],
        "Değer": [
            int(daily_players),
            int(retained_players),
            int(paying_players),
            int(monthly_robux),
            int(net_robux),
            f"${usd_income:,.2f}",
            f"₺{try_income:,.2f}"
        ]
    })

    st.dataframe(df, use_container_width=True)

    # --------------------------------------------------
    # CHART
    # --------------------------------------------------
    st.subheader("📉 Roblox Kesinti Dağılımı")

    chart_df = pd.DataFrame({
        "Robux": [
            monthly_robux * ROBLOX_CUT,
            net_robux
        ]
    }, index=["Roblox Kesintisi", "Sana Kalan"])

    st.bar_chart(chart_df)

    st.info(
        "🔎 Bu hesaplama Roblox geliştirici topluluğu ortalamalarına dayanır. "
        "Gerçek sonuçlar oyun kalitesine ve güncellemelere göre değişir."
    )
