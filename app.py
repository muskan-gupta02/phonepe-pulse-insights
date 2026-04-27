"""
PhonePe Pulse – Interactive Streamlit Dashboard
Run: streamlit run app.py
"""

import warnings
warnings.filterwarnings("ignore")

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import mysql.connector


# ── Page configuration ────────────────────────────────────────
st.set_page_config(
    page_title  = "PhonePe Pulse Insights",
    page_icon   = "📱",
    layout      = "wide",
    initial_sidebar_state = "expanded",
)

# ── Custom CSS for PhonePe purple theme ───────────────────────
st.markdown("""
<style>
    .main { background-color: #f5f0ff; }
    h1, h2, h3 { color: #5f259f; }
    .metric-card {
        background: white;
        border-left: 4px solid #5f259f;
        padding: 16px 20px;
        border-radius: 8px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.08);
    }
    .metric-label { color: #888; font-size: 0.85rem; }
    .metric-value { color: #5f259f; font-size: 1.6rem; font-weight: 700; }
</style>
""", unsafe_allow_html=True)


# ── Database helper ───────────────────────────────────────────
@st.cache_resource
def get_connection():
    return mysql.connector.connect(
        host     = st.secrets.get("DB_HOST", "localhost"),
        user     = st.secrets.get("DB_USER", "root"),
        password = st.secrets.get("DB_PASSWORD", "your_password"),
        database = st.secrets.get("DB_NAME", "phonepe_pulse"),
    )

@st.cache_data(ttl=600)
def load_table(sql: str) -> pd.DataFrame:
    conn = get_connection()
    return pd.read_sql(sql, conn)


# ── Data loading ──────────────────────────────────────────────
@st.cache_data(ttl=600)
def load_all():
    agg_txn = load_table("SELECT * FROM aggregated_transaction")
    agg_usr = load_table("SELECT * FROM aggregated_user")
    agg_ins = load_table("SELECT * FROM aggregated_insurance")
    map_txn = load_table("SELECT * FROM map_transaction")
    top_txn = load_table("SELECT * FROM top_transaction")

    # Feature engineering
    for df in [agg_txn, agg_ins]:
        df['period'] = df['year'].astype(str) + '-Q' + df['quarter'].astype(str)
    agg_txn['amount_crore'] = agg_txn['transaction_amount'] / 1e7
    agg_txn['avg_ticket']   = agg_txn['transaction_amount'] / agg_txn['transaction_count'].replace(0, np.nan)
    agg_usr['period']       = agg_usr['year'].astype(str) + '-Q' + agg_usr['quarter'].astype(str)

    return agg_txn, agg_usr, agg_ins, map_txn, top_txn


# ── Load data & handle connection error gracefully ────────────
try:
    agg_txn, agg_usr, agg_ins, map_txn, top_txn = load_all()
    data_loaded = True
except Exception as exc:
    st.error(f"⚠️  Could not connect to MySQL: {exc}")
    st.info("Update the DB credentials in `.streamlit/secrets.toml` and restart.")
    data_loaded = False
    st.stop()


# ── Sidebar – Global Filters ──────────────────────────────────
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/thumb/5/5f/PhonePe_Logo.svg/320px-PhonePe_Logo.svg.png",
                 use_column_width=True)
st.sidebar.title("🔍 Filters")

all_years   = sorted(agg_txn['year'].unique())
all_states  = sorted(agg_txn['state'].unique())
all_quarters = [1, 2, 3, 4]

sel_years    = st.sidebar.multiselect("Year",    all_years,    default=all_years)
sel_quarters = st.sidebar.multiselect("Quarter", all_quarters, default=all_quarters)
sel_states   = st.sidebar.multiselect("State",   all_states,   default=all_states[:10])

# Apply global filters
mask = (
    agg_txn['year'].isin(sel_years) &
    agg_txn['quarter'].isin(sel_quarters) &
    agg_txn['state'].isin(sel_states)
)
filtered_txn = agg_txn[mask]
filtered_usr = agg_usr[agg_usr['state'].isin(sel_states)]
filtered_ins = agg_ins[agg_ins['state'].isin(sel_states)]
filtered_map = map_txn[map_txn['state'].isin(sel_states)]


# ── Page title ────────────────────────────────────────────────
st.title("📱 PhonePe Pulse – Transaction Insights Dashboard")
st.markdown("*Aggregated view of digital payment patterns across India.*")
st.divider()


# ── KPI Cards ────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)

total_txn    = filtered_txn['transaction_count'].sum()
total_amount = filtered_txn['transaction_amount'].sum()
total_users  = filtered_usr['user_count'].sum()
total_ins    = filtered_ins['insurance_amount'].sum()

k1.markdown(f"""<div class="metric-card">
  <div class="metric-label">Total Transactions</div>
  <div class="metric-value">{total_txn/1e6:,.1f}M</div>
</div>""", unsafe_allow_html=True)

k2.markdown(f"""<div class="metric-card">
  <div class="metric-label">Total Amount (₹ Crore)</div>
  <div class="metric-value">₹{total_amount/1e7:,.0f}Cr</div>
</div>""", unsafe_allow_html=True)

k3.markdown(f"""<div class="metric-card">
  <div class="metric-label">Registered Users</div>
  <div class="metric-value">{total_users/1e6:,.1f}M</div>
</div>""", unsafe_allow_html=True)

k4.markdown(f"""<div class="metric-card">
  <div class="metric-label">Insurance Premium (₹ Cr)</div>
  <div class="metric-value">₹{total_ins/1e7:,.0f}Cr</div>
</div>""", unsafe_allow_html=True)

st.divider()


# ── Tab Layout ────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Transaction Overview",
    "🗺️  Geographic Analysis",
    "📱 User & Device",
    "🛡️  Insurance",
    "🔝 Top Performers",
])


# ══════════════════════════════════════════════════════════════
# TAB 1 – Transaction Overview
# ══════════════════════════════════════════════════════════════
with tab1:
    st.subheader("Transaction Trends")

    col_a, col_b = st.columns(2)

    with col_a:
        period_data = (
            filtered_txn.groupby(['year', 'quarter', 'period'])
            .agg(count=('transaction_count', 'sum'), amount=('amount_crore', 'sum'))
            .reset_index().sort_values(['year', 'quarter'])
        )
        fig = px.line(period_data, x='period', y='count', markers=True,
                      title='Quarterly Transaction Count',
                      labels={'count': 'Transactions', 'period': 'Quarter'},
                      color_discrete_sequence=['#5f259f'])
        fig.update_layout(xaxis_tickangle=-40)
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        cat_data = (
            filtered_txn.groupby('transaction_type')
            .agg(count=('transaction_count', 'sum'), amount=('amount_crore', 'sum'))
            .reset_index().sort_values('count', ascending=False)
        )
        fig2 = px.bar(cat_data, x='transaction_type', y='count',
                      title='Transaction Count by Category',
                      labels={'count': 'Count', 'transaction_type': 'Category'},
                      color='count', color_continuous_scale='Purples')
        fig2.update_layout(xaxis_tickangle=-30)
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Payment Category Mix Over Time")
    cat_time = (
        filtered_txn.groupby(['period', 'year', 'quarter', 'transaction_type'])['transaction_count']
        .sum().reset_index().sort_values(['year', 'quarter'])
    )
    fig3 = px.area(cat_time, x='period', y='transaction_count', color='transaction_type',
                   title='Category Share Over Quarters',
                   labels={'transaction_count': 'Transactions', 'period': 'Quarter'})
    fig3.update_layout(xaxis_tickangle=-40)
    st.plotly_chart(fig3, use_container_width=True)


# ══════════════════════════════════════════════════════════════
# TAB 2 – Geographic Analysis
# ══════════════════════════════════════════════════════════════
with tab2:
    st.subheader("State-Level Transaction Volume")

    state_geo = (
        filtered_txn.groupby('state')
        .agg(total_count=('transaction_count', 'sum'),
             total_crore=('amount_crore', 'sum'))
        .reset_index()
    )

    top_n = st.slider("Show top N states", 5, len(state_geo), 15)
    top_states = state_geo.nlargest(top_n, 'total_count')

    col1, col2 = st.columns(2)
    with col1:
        fig_bar = px.bar(top_states.sort_values('total_count'),
                         x='total_count', y='state', orientation='h',
                         title=f'Top {top_n} States – Transaction Count',
                         color='total_count', color_continuous_scale='Purples',
                         labels={'total_count': 'Total Transactions', 'state': ''})
        st.plotly_chart(fig_bar, use_container_width=True)

    with col2:
        fig_pie = px.pie(top_states, names='state', values='total_crore',
                         title=f'Transaction Value Share – Top {top_n} States',
                         color_discrete_sequence=px.colors.sequential.Purpor)
        st.plotly_chart(fig_pie, use_container_width=True)

    st.subheader("District-Level Drilldown")
    selected_state = st.selectbox("Select State", sorted(filtered_map['state'].unique()))
    district_data = (
        filtered_map[filtered_map['state'] == selected_state]
        .groupby('district')
        .agg(count=('transaction_count', 'sum'), amount=('transaction_amount', 'sum'))
        .reset_index().sort_values('count', ascending=False).head(20)
    )
    fig_dist = px.bar(district_data, x='district', y='count',
                      title=f'Top Districts – {selected_state}',
                      color='amount', color_continuous_scale='Mint',
                      labels={'count': 'Transaction Count', 'district': 'District'})
    fig_dist.update_layout(xaxis_tickangle=-40)
    st.plotly_chart(fig_dist, use_container_width=True)


# ══════════════════════════════════════════════════════════════
# TAB 3 – User & Device
# ══════════════════════════════════════════════════════════════
with tab3:
    st.subheader("Mobile Brand Distribution")

    brand_data = (
        filtered_usr.groupby('brand')['user_count']
        .sum().reset_index().sort_values('user_count', ascending=False)
    )
    top_brands = brand_data.head(8)

    col3, col4 = st.columns(2)
    with col3:
        fig_brand = px.pie(top_brands, names='brand', values='user_count',
                           title='User Share by Mobile Brand',
                           color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_brand, use_container_width=True)

    with col4:
        fig_brand_bar = px.bar(top_brands, x='brand', y='user_count',
                               title='Total Users by Brand',
                               color='user_count', color_continuous_scale='Purples',
                               labels={'user_count': 'Users', 'brand': 'Brand'})
        st.plotly_chart(fig_brand_bar, use_container_width=True)

    st.subheader("User Growth Over Quarters")
    user_time = (
        filtered_usr.groupby(['year', 'quarter', 'period'])['user_count']
        .sum().reset_index().sort_values(['year', 'quarter'])
    )
    fig_user_trend = px.bar(user_time, x='period', y='user_count',
                            title='Quarterly Registered User Count',
                            color_discrete_sequence=['#5f259f'])
    fig_user_trend.update_layout(xaxis_tickangle=-40)
    st.plotly_chart(fig_user_trend, use_container_width=True)


# ══════════════════════════════════════════════════════════════
# TAB 4 – Insurance
# ══════════════════════════════════════════════════════════════
with tab4:
    st.subheader("Insurance Metrics")

    ins_state = (
        filtered_ins.groupby('state')
        .agg(count=('insurance_count', 'sum'), amount=('insurance_amount', 'sum'))
        .reset_index().sort_values('amount', ascending=False)
    )

    col5, col6 = st.columns(2)
    with col5:
        fig_ins = px.bar(ins_state.head(15), x='state', y='amount',
                         title='Insurance Premium Amount by State',
                         color='count', color_continuous_scale='Teal',
                         labels={'amount': '₹ Premium', 'state': 'State'})
        fig_ins.update_layout(xaxis_tickangle=-40)
        st.plotly_chart(fig_ins, use_container_width=True)

    with col6:
        ins_time = (
            filtered_ins.groupby(['year', 'quarter', 'period'])
            .agg(count=('insurance_count', 'sum'), amount=('insurance_amount', 'sum'))
            .reset_index().sort_values(['year', 'quarter'])
        )
        fig_ins_trend = px.line(ins_time, x='period', y='amount', markers=True,
                                title='Insurance Premium Growth',
                                color_discrete_sequence=['teal'],
                                labels={'amount': '₹ Premium', 'period': 'Quarter'})
        fig_ins_trend.update_layout(xaxis_tickangle=-40)
        st.plotly_chart(fig_ins_trend, use_container_width=True)


# ══════════════════════════════════════════════════════════════
# TAB 5 – Top Performers
# ══════════════════════════════════════════════════════════════
with tab5:
    st.subheader("Top Districts & Pincodes")

    entity_type = st.radio("Entity Type", ["districts", "pincodes"], horizontal=True)

    top_entity = (
        top_txn[top_txn['entity_type'] == entity_type]
        .groupby(['state', 'entity_name'])
        .agg(count=('transaction_count', 'sum'), amount=('transaction_amount', 'sum'))
        .reset_index().sort_values('amount', ascending=False).head(20)
    )

    fig_top = px.treemap(
        top_entity, path=['state', 'entity_name'],
        values='amount', color='count',
        color_continuous_scale='RdPu',
        title=f'Top 20 {entity_type.title()} – Transaction Value'
    )
    st.plotly_chart(fig_top, use_container_width=True)

    st.dataframe(
        top_entity.rename(columns={
            'entity_name': entity_type[:-1].title(),
            'count': 'Transactions',
            'amount': '₹ Amount'
        }),
        use_container_width=True
    )


# ── Footer ────────────────────────────────────────────────────
st.divider()
st.markdown(
    "<center><small>Data sourced from PhonePe/pulse GitHub repository • Built with Streamlit & Plotly</small></center>",
    unsafe_allow_html=True
)
