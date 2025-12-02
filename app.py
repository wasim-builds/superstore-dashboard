import pandas as pd
import streamlit as st
import plotly.express as px
import os
import warnings

# Suppress pandas FutureWarning
warnings.filterwarnings("ignore", category=FutureWarning)

# Set page configuration
st.set_page_config(
    page_title="Superstore Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Power BI look
st.markdown("""
<style>
    .stApp {
        background-color: #f0f2f6;
    }
    .kpi-card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
        text-align: center;
    }
    .kpi-title {
        color: #666;
        font-size: 14px;
        margin-bottom: 5px;
    }
    .kpi-value {
        color: #333;
        font-size: 24px;
        font-weight: bold;
    }
    .chart-container {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    div[data-testid="stSidebar"] {
        background-color: #2c3e50;
    }
    div[data-testid="stSidebar"] * {
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    file_path = os.path.join(os.path.dirname(__file__), 'superstore.csv')
    df = pd.read_csv(file_path, encoding='ISO-8859-1')
    df['Order Date'] = pd.to_datetime(df['Order Date'])
    df['Ship Date'] = pd.to_datetime(df['Ship Date'])
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# Sidebar Filters
st.sidebar.header("Filter Panel")

# Date Range
min_date = df['Order Date'].min()
max_date = df['Order Date'].max()
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Region
regions = sorted(df['Region'].unique().tolist())
selected_region = st.sidebar.multiselect("Select Region", regions, default=regions)

# Category
categories = sorted(df['Product Category'].unique().tolist())
selected_category = st.sidebar.multiselect("Select Category", categories, default=categories)

# Apply Filters
if len(date_range) == 2:
    start_date, end_date = date_range
    mask = (
        (df['Order Date'] >= pd.to_datetime(start_date)) & 
        (df['Order Date'] <= pd.to_datetime(end_date)) &
        (df['Region'].isin(selected_region)) &
        (df['Product Category'].isin(selected_category))
    )
    filtered_df = df.loc[mask]
else:
    st.info("Please select a valid date range")
    st.stop()

# Main Dashboard Layout
st.title("📊 Superstore Executive Dashboard")

# KPI Section
kpi1, kpi2, kpi3, kpi4 = st.columns(4)

total_sales = filtered_df['Sales'].sum()
total_profit = filtered_df['Profit'].sum()
total_orders = filtered_df['Order ID'].nunique()
avg_discount = filtered_df['Discount'].mean() * 100

with kpi1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">Total Sales</div>
        <div class="kpi-value">${total_sales:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

with kpi2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">Total Profit</div>
        <div class="kpi-value" style="color: {'green' if total_profit > 0 else 'red'}">${total_profit:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

with kpi3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">Total Orders</div>
        <div class="kpi-value">{total_orders:,}</div>
    </div>
    """, unsafe_allow_html=True)

with kpi4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">Avg Discount</div>
        <div class="kpi-value">{avg_discount:.1f}%</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Charts Section 1
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Sales Trend Over Time")
    sales_over_time = filtered_df.groupby(pd.Grouper(key='Order Date', freq='ME'))['Sales'].sum().reset_index()
    fig_line = px.line(sales_over_time, x='Order Date', y='Sales', template="plotly_white")
    fig_line.update_traces(line_color='#0078D4', line_width=3)
    fig_line.update_layout(margin=dict(l=20, r=20, t=30, b=20), height=350)
    st.plotly_chart(fig_line, width='stretch')

with col2:
    st.subheader("Sales by Category")
    sales_by_cat = filtered_df.groupby('Product Category')['Sales'].sum().reset_index()
    fig_donut = px.pie(sales_by_cat, values='Sales', names='Product Category', hole=0.5, template="plotly_white")
    fig_donut.update_traces(textposition='inside', textinfo='percent+label')
    fig_donut.update_layout(margin=dict(l=20, r=20, t=30, b=20), height=350, showlegend=False)
    st.plotly_chart(fig_donut, width='stretch')

# Charts Section 2
col3, col4 = st.columns([1, 2])

with col3:
    st.subheader("Profit by Region")
    profit_by_region = filtered_df.groupby('Region')['Profit'].sum().reset_index().sort_values('Profit', ascending=True)
    fig_bar = px.bar(profit_by_region, x='Profit', y='Region', orientation='h', template="plotly_white")
    fig_bar.update_traces(marker_color='#2b5c8a')
    fig_bar.update_layout(margin=dict(l=20, r=20, t=30, b=20), height=350)
    st.plotly_chart(fig_bar, width='stretch')

with col4:
    st.subheader("Top 10 Products by Sales")
    top_products = filtered_df.groupby('Product Name')['Sales'].sum().nlargest(10).reset_index().sort_values('Sales', ascending=True)
    fig_bar2 = px.bar(top_products, x='Sales', y='Product Name', orientation='h', template="plotly_white")
    fig_bar2.update_traces(marker_color='#0078D4')
    fig_bar2.update_layout(margin=dict(l=20, r=20, t=30, b=20), height=350)
    st.plotly_chart(fig_bar2, width='stretch')

# Data Table
with st.expander("View Raw Data"):
    st.dataframe(filtered_df)
