import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, datetime
# Note: No file I/O — data lives in session_state for cloud compatibility

st.set_page_config(page_title="Expense Tracker", page_icon="💸", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .main { background-color: #0f0f11; }
    .block-container { padding: 2rem 2rem 1rem; }
    .metric-card { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); border: 1px solid #2a2a4a; border-radius: 16px; padding: 1.4rem 1.6rem; margin-bottom: 0.5rem; }
    .metric-label { color: #6b7db3; font-size: 0.78rem; font-weight: 500; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 0.4rem; }
    .metric-value { color: #e8e8f0; font-family: 'DM Mono', monospace; font-size: 1.9rem; font-weight: 500; line-height: 1; }
    .metric-value.danger { color: #ff6b6b; }
    .metric-value.safe { color: #51cf66; }
    .metric-value.warning { color: #ffd43b; }
    .metric-sub { color: #4a5568; font-size: 0.75rem; margin-top: 0.3rem; }
    .section-title { color: #c8cce0; font-size: 1rem; font-weight: 600; letter-spacing: 0.04em; margin: 1.5rem 0 0.8rem; padding-bottom: 0.4rem; border-bottom: 1px solid #1f1f35; }
    [data-testid="stSidebar"] { background-color: #0d0d14; border-right: 1px solid #1f1f35; }
    .stTextInput > div > div > input, .stNumberInput > div > div > input, .stDateInput > div > div > input { background-color: #141420 !important; border: 1px solid #2a2a4a !important; color: #e0e0f0 !important; border-radius: 10px !important; }
    .stSelectbox > div > div { background-color: #141420 !important; border: 1px solid #2a2a4a !important; border-radius: 10px !important; }
    .stButton > button { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important; color: white !important; border: none !important; border-radius: 10px !important; font-weight: 600 !important; padding: 0.55rem 1.5rem !important; width: 100%; transition: opacity 0.2s; }
    .stButton > button:hover { opacity: 0.88; }
    #MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

CATEGORIES = {
    "🍔 Food & Dining": "#ff6b6b",
    "🚗 Transport": "#ffd43b",
    "🏠 Housing": "#74c0fc",
    "💊 Health": "#51cf66",
    "🎬 Entertainment": "#cc5de8",
    "🛍️ Shopping": "#ff922b",
    "📚 Education": "#20c997",
    "💡 Utilities": "#a9e34b",
    "✈️ Travel": "#f06595",
    "📦 Other": "#868e96",
}

def to_df(data):
    if not data:
        return pd.DataFrame(columns=["date", "description", "category", "amount", "note"])
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    df["amount"] = df["amount"].astype(float)
    return df.sort_values("date", ascending=False).reset_index(drop=True)

if "expenses" not in st.session_state:
    st.session_state.expenses = []
if "monthly_budget" not in st.session_state:
    st.session_state.monthly_budget = 15000.0

with st.sidebar:
    st.markdown("## 💸 Expense Tracker")
    st.markdown("---")
    st.markdown("### 🎯 Monthly Budget")
    budget_input = st.number_input("Set Budget (₹)", min_value=100.0, max_value=1_000_000.0, value=st.session_state.monthly_budget, step=500.0, format="%.0f")
    st.session_state.monthly_budget = budget_input
    st.markdown("---")
    st.markdown("### ➕ Add Expense")
    with st.form("add_expense", clear_on_submit=True):
        desc = st.text_input("Description", placeholder="e.g. Lunch at canteen")
        amt = st.number_input("Amount (₹)", min_value=1.0, max_value=500000.0, step=10.0, format="%.2f")
        cat = st.selectbox("Category", list(CATEGORIES.keys()))
        exp_date = st.date_input("Date", value=date.today())
        note = st.text_input("Note (optional)", placeholder="Any extra detail")
        submitted = st.form_submit_button("Add Expense")
        if submitted:
            if not desc:
                st.error("Please enter a description.")
            else:
                st.session_state.expenses.append({"date": str(exp_date), "description": desc, "category": cat, "amount": amt, "note": note})
                st.success(f"Added ₹{amt:.0f} for {desc}!")
    st.markdown("---")
    if st.button("🗑️ Clear All Data"):
        st.session_state.expenses = []
        st.rerun()

df = to_df(st.session_state.expenses)
now = datetime.now()
budget = st.session_state.monthly_budget
df_month = df[(df["date"].dt.month == now.month) & (df["date"].dt.year == now.year)] if not df.empty else df.copy()
total_month = df_month["amount"].sum() if not df_month.empty else 0
total_all = df["amount"].sum() if not df.empty else 0
remaining = budget - total_month
pct_used = (total_month / budget * 100) if budget > 0 else 0
txn_count = len(df_month) if not df_month.empty else 0
avg_txn = (total_month / txn_count) if txn_count > 0 else 0

st.markdown("## 💸 Personal Expense Dashboard")
st.markdown(f"<span style='color:#4a5568;font-size:0.85rem'>{now.strftime('%B %Y')} — tracking your spending</span>", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
val_color = "danger" if pct_used > 90 else ("warning" if pct_used > 70 else "safe")
rem_color = "danger" if remaining < 0 else "safe"
with c1:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>This Month</div><div class='metric-value {val_color}'>₹{total_month:,.0f}</div><div class='metric-sub'>{pct_used:.1f}% of budget used</div></div>", unsafe_allow_html=True)
with c2:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>Remaining</div><div class='metric-value {rem_color}'>₹{remaining:,.0f}</div><div class='metric-sub'>Budget ₹{budget:,.0f}</div></div>", unsafe_allow_html=True)
with c3:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>Transactions</div><div class='metric-value'>{txn_count}</div><div class='metric-sub'>Avg ₹{avg_txn:,.0f} per expense</div></div>", unsafe_allow_html=True)
with c4:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>All Time Spent</div><div class='metric-value'>₹{total_all:,.0f}</div><div class='metric-sub'>{len(df)} total records</div></div>", unsafe_allow_html=True)

bar_color = "#ff6b6b" if pct_used > 90 else ("#ffd43b" if pct_used > 70 else "#51cf66")
fill = min(pct_used, 100)
st.markdown(f"""<div style='margin:1.2rem 0 0.5rem'><div style='display:flex;justify-content:space-between;margin-bottom:6px'><span style='color:#6b7db3;font-size:0.8rem;font-weight:500'>BUDGET USAGE</span><span style='color:{bar_color};font-family:"DM Mono",monospace;font-size:0.8rem'>{pct_used:.1f}%</span></div><div style='background:#1a1a2e;border-radius:100px;height:10px;overflow:hidden'><div style='background:{bar_color};width:{fill}%;height:100%;border-radius:100px'></div></div></div>""", unsafe_allow_html=True)

if not df.empty:
    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown("<div class='section-title'>Spending by Category (this month)</div>", unsafe_allow_html=True)
        if not df_month.empty:
            cat_data = df_month.groupby("category")["amount"].sum().reset_index().sort_values("amount", ascending=False)
            fig_pie = px.pie(cat_data, values="amount", names="category", color_discrete_sequence=[CATEGORIES.get(c, "#868e96") for c in cat_data["category"]], hole=0.55)
            fig_pie.update_traces(textposition="outside", textinfo="label+percent", textfont=dict(family="DM Sans", size=11, color="#c8cce0"), marker=dict(line=dict(color="#0f0f11", width=2)))
            fig_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="DM Sans", color="#c8cce0"), showlegend=False, margin=dict(t=10,b=10,l=10,r=10), height=300)
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No data for this month yet.")
    with col_right:
        st.markdown("<div class='section-title'>Daily Spending (this month)</div>", unsafe_allow_html=True)
        if not df_month.empty:
            daily = df_month.groupby(df_month["date"].dt.date)["amount"].sum().reset_index()
            daily.columns = ["date", "amount"]
            fig_bar = px.bar(daily, x="date", y="amount", color_discrete_sequence=["#667eea"])
            fig_bar.update_traces(marker_line_width=0)
            fig_bar.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="DM Sans", color="#c8cce0"), xaxis=dict(showgrid=False, color="#4a5568"), yaxis=dict(showgrid=True, gridcolor="#1a1a2e", color="#4a5568", tickprefix="₹"), margin=dict(t=10,b=10,l=0,r=0), height=300, bargap=0.3)
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("No data for this month yet.")
    if len(df) > 1:
        st.markdown("<div class='section-title'>Monthly Spending Trend (all time)</div>", unsafe_allow_html=True)
        df["month"] = df["date"].dt.to_period("M").astype(str)
        monthly = df.groupby("month")["amount"].sum().reset_index()
        fig_line = px.line(monthly, x="month", y="amount", markers=True, color_discrete_sequence=["#51cf66"])
        fig_line.update_traces(line=dict(width=2.5), marker=dict(size=8))
        fig_line.add_hline(y=budget, line_dash="dot", line_color="#ffd43b", annotation_text=f"Budget ₹{budget:,.0f}", annotation_font_color="#ffd43b", annotation_font_size=11)
        fig_line.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="DM Sans", color="#c8cce0"), xaxis=dict(showgrid=False, color="#4a5568"), yaxis=dict(showgrid=True, gridcolor="#1a1a2e", color="#4a5568", tickprefix="₹"), margin=dict(t=20,b=10,l=0,r=0), height=240)
        st.plotly_chart(fig_line, use_container_width=True)
    st.markdown("<div class='section-title'>Recent Transactions</div>", unsafe_allow_html=True)
    fc1, fc2, fc3 = st.columns([2, 2, 1])
    with fc1:
        cat_filter = st.multiselect("Filter by category", list(CATEGORIES.keys()), default=[])
    with fc2:
        month_options = ["All time"] + sorted(df["date"].dt.to_period("M").astype(str).unique().tolist(), reverse=True)
        month_filter = st.selectbox("Filter by month", month_options)
    with fc3:
        sort_by = st.selectbox("Sort by", ["Date ↓", "Amount ↓", "Amount ↑"])
    filtered = df.copy()
    if cat_filter:
        filtered = filtered[filtered["category"].isin(cat_filter)]
    if month_filter != "All time":
        filtered = filtered[filtered["date"].dt.to_period("M").astype(str) == month_filter]
    if sort_by == "Amount ↓":
        filtered = filtered.sort_values("amount", ascending=False)
    elif sort_by == "Amount ↑":
        filtered = filtered.sort_values("amount", ascending=True)
    display_df = filtered[["date", "description", "category", "amount", "note"]].copy()
    display_df["date"] = display_df["date"].dt.strftime("%d %b %Y")
    display_df["amount"] = display_df["amount"].apply(lambda x: f"₹{x:,.2f}")
    display_df.columns = ["Date", "Description", "Category", "Amount", "Note"]
    st.dataframe(display_df, use_container_width=True, hide_index=True, height=300)
    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Export to CSV", data=csv, file_name=f"expenses_{now.strftime('%Y_%m')}.csv", mime="text/csv")
else:
    st.markdown("<div style='text-align:center;padding:4rem 0'><div style='font-size:3rem;margin-bottom:1rem'>💳</div><div style='font-size:1.1rem;color:#4a5568'>No expenses yet — add your first one from the sidebar!</div></div>", unsafe_allow_html=True)

st.markdown("<div style='text-align:center;padding:2rem 0 0.5rem;color:#2a2a4a;font-size:0.75rem'>Built with Streamlit · Deployed on Streamlit Cloud</div>", unsafe_allow_html=True)