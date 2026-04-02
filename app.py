import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(layout='wide')

# ======================
# DATA LOADING
# ======================
DATA_URL = 'https://raw.githubusercontent.com/itsmathematicsboy/Advertisement-Performance-Analytics/main/Data%20Ads.csv'

@st.cache_data
def load_data(url):
    return pd.read_csv(url)

data = load_data(DATA_URL)

# ======================
# STANDARDIZE COLUMNS
# ======================
data = data.rename(columns={
    'created_date': 'Date',
    'purchase_value': 'Revenue',
    'amount_spent': 'Cost Ads',
    'impressions': 'Impressions',
    'clicks': 'Clicks',
    'add_to_cart': 'Add to Cart',
    'purchase': 'Purchase'
})

data['Date'] = pd.to_datetime(data['Date'])

# Extract Industry from account_name
data['Industry'] = data['account_name'].str.split(' - ').str[1]

# ======================
# METRIC FUNCTIONS
# ======================
def revenue_metric(rev):
    return np.round(rev.mean(), 0), np.round(rev.sum(), 0)

def ctr_metric(imp, clk):
    return np.round((clk.sum() / imp.sum()) * 100, 2) if imp.sum() > 0 else 0

def roas_metric(rev, cost):
    return np.round((rev.sum() / cost.sum()) * 100, 2) if cost.sum() > 0 else 0

# ======================
# SIDEBAR FILTER
# ======================
with st.sidebar:
    st.title('Filter')
    industry = st.radio('Industry', ['All', 'Fashion', 'Beauty', 'FMCG'], key='Industry')

# ======================
# FILTER LOGIC
# ======================
df = data if industry == 'All' else data[data['Industry'] == industry]

# ======================
# TABS
# ======================
tab1, tab2, tab3, tab4 = st.tabs([
    'Overview',
    'Industry',
    'Funnel',
    'Time Series'
])

# ======================
# TAB 1: OVERVIEW
# ======================
with tab1:
    st.header('Overview Performance')

    avg_rev, total_rev = revenue_metric(df['Revenue'])
    ctr = ctr_metric(df['Impressions'], df['Clicks'])
    roas = roas_metric(df['Revenue'], df['Cost Ads'])

    col1, col2, col3 = st.columns(3)
    col1.metric('Avg Revenue', f"{avg_rev:,.0f}")
    col2.metric('CTR (%)', f"{ctr}")
    col3.metric('ROAS (%)', f"{roas}")

    monthly = df.groupby(pd.Grouper(key='Date', freq='ME')).sum(numeric_only=True).reset_index()

    fig = px.line(
        monthly,
        x='Date',
        y=['Revenue', 'Cost Ads'],
        title='Revenue vs Cost Trend'
    )
    st.plotly_chart(fig, use_container_width=True)

# ======================
# TAB 2: INDUSTRY
# ======================
with tab2:
    st.header('Industry Analysis')

    industry_perf = df.groupby('Industry').agg({
        'Revenue': 'sum',
        'Cost Ads': 'sum'
    }).reset_index()

    industry_perf['ROAS (%)'] = (industry_perf['Revenue'] / industry_perf['Cost Ads']) * 100

    col1, col2 = st.columns(2)

    fig1 = px.bar(industry_perf, x='Industry', y='Revenue', title='Revenue per Industry')
    fig2 = px.bar(industry_perf, x='Industry', y='ROAS (%)', title='ROAS per Industry')

    col1.plotly_chart(fig1, use_container_width=True)
    col2.plotly_chart(fig2, use_container_width=True)

# ======================
# TAB 3: FUNNEL
# ======================
with tab3:
    st.header('Conversion Funnel')

    funnel = df[['Impressions', 'Clicks', 'Add to Cart', 'Purchase']].sum()

    fig = go.Figure(go.Funnel(
        y=funnel.index,
        x=funnel.values,
        textinfo='value+percent initial'
    ))

    st.plotly_chart(fig, use_container_width=True)

# ======================
# TAB 4: TIME SERIES
# ======================
with tab4:
    st.header('Seasonality & Trend')

    monthly = df.groupby(pd.Grouper(key='Date', freq='ME')).sum(numeric_only=True).reset_index()
    monthly['ROAS (%)'] = (monthly['Revenue'] / monthly['Cost Ads']) * 100

    fig1 = px.line(monthly, x='Date', y='Revenue', title='Monthly Revenue')
    fig2 = px.bar(monthly, x='Date', y='ROAS (%)', title='Monthly ROAS')

    st.plotly_chart(fig1, use_container_width=True)
    st.plotly_chart(fig2, use_container_width=True)

st.success('Dashboard loaded successfully')
