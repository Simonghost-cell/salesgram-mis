import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="SalesGram MIS", page_icon="📸", layout="wide")

st.markdown("""
<style>
    .stApp { background: radial-gradient(circle at top right, #1a1025 0%, #0a0a0a 45%, #050505 100%); color: #FAFAFA; }
    [data-testid="stSidebar"] { background: rgba(18, 18, 18, 0.92); border-right: 1px solid rgba(255,255,255,0.08); box-shadow: 8px 0 30px rgba(0,0,0,0.6); }
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #1b1b1f, #111114); border-radius: 18px; padding: 20px;
        border: 1px solid rgba(255,255,255,0.08); border-top: 3px solid #E1306C;
        box-shadow: 0 14px 28px rgba(0,0,0,0.65), inset 0 1px 0 rgba(255,255,255,0.1);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }
    div[data-testid="stMetric"]:hover { transform: translateY(-6px); box-shadow: 0 22px 40px rgba(0,0,0,0.85), 0 8px 20px rgba(225,48,108,0.25); }
    div[data-testid="stPlotlyChart"] {
        background: linear-gradient(145deg, #16161a, #0e0e11); border-radius: 20px; padding: 14px;
        border: 1px solid rgba(255,255,255,0.07); box-shadow: 0 16px 35px rgba(0,0,0,0.75);
        transition: transform 0.25s ease;
    }
    div[data-testid="stPlotlyChart"]:hover { transform: translateY(-5px); }
    .stButton > button, div[data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(45deg, #833AB4, #E1306C, #F77737) !important; color: white !important;
        font-weight: 700 !important; border: none !important; border-radius: 12px !important;
        box-shadow: 0 8px 20px rgba(225,48,108,0.35) !important;
    }
    div[data-testid="stForm"] {
        background: linear-gradient(145deg, #18181c, #101013); border-radius: 24px; padding: 28px;
        border: 1px solid rgba(255,255,255,0.1); box-shadow: 0 25px 50px rgba(0,0,0,0.85);
    }
    .ig-title {
        background: linear-gradient(45deg, #F77737, #E1306C, #833AB4);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        font-size: 2.3rem; font-weight: 800; margin-bottom: 0;
    }
</style>
""", unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_region = None

USERS = {"admin123": "ALL", "north123": "North", "south123": "South", "east123": "East", "west123": "West"}
IG_COLORS = ["#E1306C", "#833AB4", "#F77737", "#FCAF45", "#5851DB"]

if not st.session_state.logged_in:
    st.markdown("<style>[data-testid='stSidebar'] {display: none;}</style>", unsafe_allow_html=True)
    _, col_center, _ = st.columns([1, 1.3, 1])
    with col_center:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown('<p class="ig-title">📸 SalesGram MIS</p>', unsafe_allow_html=True)
        st.caption("Live Executive Feed • Role-Protected Analytics")
        with st.form("login_form"):
            password = st.text_input("Access Password", type="password", placeholder="Enter password...")
            if st.form_submit_button("Log In to Feed", use_container_width=True):
                if password in USERS:
                    st.session_state.logged_in = True
                    st.session_state.user_region = USERS[password]
                    st.rerun()
                else:
                    st.error("❌ Invalid password. Please try again.")
else:
    user_region = st.session_state.user_region
    col_title, col_sync, col_logout = st.columns([4.5, 1, 1])
    with col_title:
        st.markdown('<p class="ig-title">📸 SalesGram MIS</p>', unsafe_allow_html=True)
        st.caption(f"● Live Feed Active  |  Viewing Scope: **{user_region} Region**")
    if col_sync.button("🔄 Sync", use_container_width=True):
        st.rerun()
    if col_logout.button("🚪 Log Out", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.user_region = None
        st.rerun()

    SHEET_ID = "1h6k2ln9qO2woKvmbXseYA2TYnBl3hQVsJ0eU_jGU9kQ"
    s = chr(47)
    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid=0"

    try:
        df = pd.read_csv(url)
        for col in ["Unit Price (INR)", "Gross Sales (INR)", "Net Revenue (INR)"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col].astype(str).str.replace(",", ""), errors="coerce").fillna(0)
        if "Order Date" in df.columns:
            df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
            df["Month"] = df["Order Date"].dt.to_period("M").astype(str)
        if user_region != "ALL" and "Region" in df.columns:
            df = df[df["Region"] == user_region]

        st.sidebar.markdown("### 🎛️ Feed Filters")
        filtered_df = df.copy()
        if user_region == "ALL":
            sel_region = st.sidebar.selectbox("Region", ["All"] + sorted(filtered_df["Region"].dropna().unique().tolist()))
            if sel_region != "All":
                filtered_df = filtered_df[filtered_df["Region"] == sel_region]
        sel_cat = st.sidebar.selectbox("Category", ["All"] + sorted(filtered_df["Category"].dropna().unique().tolist()))
        if sel_cat != "All":
            filtered_df = filtered_df[filtered_df["Category"] == sel_cat]
        sel_rep = st.sidebar.selectbox("Sales Rep", ["All"] + sorted(filtered_df["Sales Rep"].dropna().unique().tolist()))
        if sel_rep != "All":
            filtered_df = filtered_df[filtered_df["Sales Rep"] == sel_rep]

        st.markdown("<br>", unsafe_allow_html=True)
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Net Revenue", f"₹{filtered_df['Net Revenue (INR)'].sum():,.0f}")
        k2.metric("Gross Sales", f"₹{filtered_df['Gross Sales (INR)'].sum():,.0f}")
        k3.metric("Total Orders", f"{len(filtered_df):,}")
        k4.metric("Units Sold", f"{int(filtered_df['Quantity'].sum()):,}")
        st.markdown("<br>", unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            fig1 = px.bar(filtered_df.groupby("Category", as_index=False)["Net Revenue (INR)"].sum(), x="Category", y="Net Revenue (INR)", color="Category", text_auto=".2s", title="Revenue by Category", color_discrete_sequence=IG_COLORS, template="plotly_dark")
            fig1.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
            st.plotly_chart(fig1, use_container_width=True)
        with c2:
            fig2 = px.area(filtered_df.groupby("Month", as_index=False)["Net Revenue (INR)"].sum().sort_values("Month"), x="Month", y="Net Revenue (INR)", markers=True, title="Monthly Revenue Pulse", color_discrete_sequence=["#E1306C"], template="plotly_dark")
            fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig2, use_container_width=True)

        c3, c4 = st.columns(2)
        with c3:
            fig3 = px.bar(filtered_df.groupby("Sales Rep", as_index=False)["Net Revenue (INR)"].sum().sort_values("Net Revenue (INR)", ascending=True), x="Net Revenue (INR)", y="Sales Rep", orientation="h", color="Sales Rep", title="Creator / Rep Leaderboard", color_discrete_sequence=IG_COLORS, template="plotly_dark")
            fig3.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
            st.plotly_chart(fig3, use_container_width=True)
        with c4:
            fig4 = px.pie(filtered_df.groupby("Payment Mode", as_index=False)["Net Revenue (INR)"].sum(), names="Payment Mode", values="Net Revenue (INR)", hole=0.5, title="Payment Mode Split", color_discrete_sequence=IG_COLORS, template="plotly_dark")
            fig4.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig4, use_container_width=True)

        st.markdown("### 🧾 Live Transaction Feed")
        st.dataframe(filtered_df.drop(columns=["Month"], errors="ignore"), use_container_width=True)

    except Exception as e:
        st.error(f"Could not read Google Sheet. Please check that Share is set to 'Anyone with the link'. Error: {e}")
