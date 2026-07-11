import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep

st.set_page_config(page_title="A/B Test Dashboard", layout="wide", initial_sidebar_state="expanded")

# Load Data
@st.cache_data
def load_data():
    try:
        users = pd.read_csv('data/users.csv')
        sessions = pd.read_csv('data/sessions.csv')
        conversions = pd.read_csv('data/conversions.csv')
    except FileNotFoundError:
        # For running from src/
        users = pd.read_csv('../data/users.csv')
        sessions = pd.read_csv('../data/sessions.csv')
        conversions = pd.read_csv('../data/conversions.csv')
        
    df = pd.merge(users, conversions, on='user_id', how='left')
    df['revenue'] = df['revenue'].fillna(0.0)
    df['converted'] = np.where(df['revenue'] > 0, 1, 0)
    df = pd.merge(df, sessions[['user_id', 'steps_completed']], on='user_id', how='left')
    return df

df = load_data()

st.sidebar.title("Filters")
device_filter = st.sidebar.selectbox("Device Type", options=["All"] + list(df['device_type'].unique()))

filtered_df = df if device_filter == "All" else df[df['device_type'] == device_filter]

st.title("E-Commerce Checkout A/B Test Results")
st.markdown("Analyze the performance of the new checkout page design.")

# KPI Metrics
conversions = filtered_df.groupby('group')['converted'].sum().reindex(['Treatment', 'Control']).values
nobs = filtered_df.groupby('group')['user_id'].count().reindex(['Treatment', 'Control']).values

cr_t = conversions[0] / nobs[0] if nobs[0] > 0 else 0
cr_c = conversions[1] / nobs[1] if nobs[1] > 0 else 0
lift = cr_t - cr_c
rel_lift = (cr_t - cr_c) / cr_c if cr_c > 0 else 0

stat, p_val = proportions_ztest(count=conversions, nobs=nobs, alternative='two-sided')

col1, col2, col3, col4 = st.columns(4)
col1.metric("Control CR", f"{cr_c:.2%}")
col2.metric("Treatment CR", f"{cr_t:.2%}", f"{rel_lift:.2%} relative")
col3.metric("Absolute Lift", f"{lift:.2%}")
col4.metric("P-Value", f"{p_val:.4f}", "Significant" if p_val < 0.05 else "Not Significant", delta_color="inverse" if p_val >= 0.05 else "normal")

st.divider()

# Charts
st.subheader("Conversion Rate Analysis")
# 95% CI
ci_c = 1.96 * np.sqrt(cr_c * (1 - cr_c) / nobs[1]) if nobs[1] > 0 else 0
ci_t = 1.96 * np.sqrt(cr_t * (1 - cr_t) / nobs[0]) if nobs[0] > 0 else 0

fig_cr = go.Figure(data=[
    go.Bar(name='Control', x=['Control'], y=[cr_c], error_y=dict(type='data', array=[ci_c]), marker_color='#1f77b4'),
    go.Bar(name='Treatment', x=['Treatment'], y=[cr_t], error_y=dict(type='data', array=[ci_t]), marker_color='#ff7f0e')
])
fig_cr.update_layout(yaxis_title="Conversion Rate", barmode='group', title="Conversion Rate with 95% CI")

st.plotly_chart(fig_cr, use_container_width=True)

st.subheader("Funnel Drop-off")
funnel_counts = {'Control': [0,0,0,0], 'Treatment': [0,0,0,0]}
for g in ['Control', 'Treatment']:
    g_df = filtered_df[filtered_df['group'] == g]
    funnel_counts[g] = [
        len(g_df),
        len(g_df[g_df['steps_completed'] >= 1]),
        len(g_df[g_df['steps_completed'] >= 2]),
        len(g_df[g_df['steps_completed'] == 3])
    ]

fig_funnel = go.Figure()
stages = ['Visit', 'Add to Cart', 'Checkout', 'Purchase']
fig_funnel.add_trace(go.Funnel(name='Control', y=stages, x=funnel_counts['Control'], marker=dict(color='#1f77b4')))
fig_funnel.add_trace(go.Funnel(name='Treatment', y=stages, x=funnel_counts['Treatment'], marker=dict(color='#ff7f0e')))
fig_funnel.update_layout(title="User Funnel Progression")

st.plotly_chart(fig_funnel, use_container_width=True)
