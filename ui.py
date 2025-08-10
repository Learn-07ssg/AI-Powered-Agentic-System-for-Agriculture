# ui.py
import streamlit as st
from ml_model import irrigation_advice, lookup_mandi_price, suggest_crop

st.set_page_config(page_title='Agri AI Prototype', layout='centered')
st.title('Agri AI — Prototype (English)')

st.markdown('A small prototype: irrigation advice, mandi prices, and crop suggestions.')

tab1, tab2, tab3 = st.tabs(['Irrigation Advice', 'Mandi Price', 'Crop Suggestion'])

with tab1:
    st.header('Irrigation Advice')
    district = st.text_input('District', value='Pune')
    crop = st.selectbox('Crop', ['Wheat', 'Tomato', 'Maize'])
    date = st.date_input('Reference date')
    if st.button('Get Advice'):
        res = irrigation_advice(district=district, date_str=str(date), crop=crop)
        st.subheader(res.get('recommendation'))
        st.write('Reason:', res.get('reason'))
        if 'suggested_depth_mm' in res:
            st.write('Suggested water depth (mm):', res['suggested_depth_mm'])
        st.write('Confidence:', f"{res.get('confidence')*100:.0f}%")

with tab2:
    st.header('Mandi Price Lookup')
    crop_m = st.selectbox('Crop (price lookup)', ['Tomato', 'Wheat', 'Onion'])
    market = st.text_input('Market (optional)')
    if st.button('Lookup Price'):
        res = lookup_mandi_price(crop_m, market if market else None)
        if res:
            st.write('Date:', res['date'])
            st.write('Market:', res['market'])
            st.write('Crop:', res['crop'])
            st.write('Price (per quintal):', res['price_per_qtl'])
        else:
            st.write('No price data found for this query in sample data.')

with tab3:
    st.header('Crop Suggestion')
    soil = st.selectbox('Soil type', ['Loamy', 'Sandy', 'Clay'])
    season = st.selectbox('Season', ['Kharif', 'Rabi'])
    if st.button('Suggest Crops'):
        res = suggest_crop(soil_type=soil, season=season)
        if res:
            for r in res:
                st.write('Crop:', r['crop'])
                st.write('Advice:', r['advice'])
                st.write('---')
        else:
            st.write('No suggestions in sample data. You can extend `data/crop_advice.csv`.')

st.markdown('---')
st.markdown('**Notes:** This is a lightweight prototype for demo. It uses very small sample datasets and simple rule-based logic. For a working pilot you would add richer datasets, RAG, and validated agronomic models.')