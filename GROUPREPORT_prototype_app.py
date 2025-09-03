import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title='Group Report - Prototype', layout='wide')
st.title('Prototype - Group Report (Budget vs Forecast vs Actual)')

uploaded_file = st.file_uploader('Upload Group Report Excel', type=['xlsx','xls'])
if uploaded_file is None:
    st.info('Upload the Excel file you provided to analyze and visualize "Budget VS Actual".')
else:
    df = pd.read_excel(uploaded_file, sheet_name='Budget VS Actual')
    st.subheader('Preview - first 10 rows')
    st.dataframe(df.head(10))

    cols = df.columns.tolist()
    label_candidates = [c for c in cols if any(k in c.lower() for k in ['account','name','entity','country','customer','client','description','account name'])]
    with st.expander('Detected label columns (choose one or none)'):
        st.write(label_candidates)

    st.subheader('Select columns for analysis')
    budget_col = st.selectbox('Budget column (if present)', options=[''] + cols)
    forecast_col = st.selectbox('Forecast column (if present)', options=[''] + cols)
    actual_col = st.selectbox('Actual column (if present)', options=[''] + cols)

    month_like = [c for c in cols if any(m in c for m in ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec','25','24'])]
    st.write('Month-like columns detected (you can select from these for timeseries):', month_like)
    timeseries_cols = st.multiselect('Select timeseries value columns (ordered)', options=month_like, default=month_like[:6])

    if budget_col and forecast_col and actual_col:
        comp_df = df[[budget_col, forecast_col, actual_col]].copy()
        comp_df = comp_df.fillna(0)
        comp_df = comp_df.reset_index().melt(id_vars='index', value_vars=[budget_col, forecast_col, actual_col],
                                            var_name='Scenario', value_name='Amount')
        fig = px.line(comp_df, x='index', y='Amount', color='Scenario', title='Budget vs Forecast vs Actual over index')
        st.plotly_chart(fig, use_container_width=True)

    if timeseries_cols:
        ts = df[timeseries_cols].copy()
        ts.index = df.index.astype(str)
        ts = ts.reset_index().melt(id_vars='index', value_vars=timeseries_cols, var_name='Period', value_name='Amount')
        fig2 = px.line(ts, x='Period', y='Amount', color='index', title='Timeseries by row index')
        st.plotly_chart(fig2, use_container_width=True)

    st.success('Prototype rendering complete.')