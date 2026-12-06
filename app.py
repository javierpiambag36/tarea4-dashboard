import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import urllib.request, zipfile, os

st.set_page_config(page_title='Energia Mundial - Dashboard', layout='wide')
st.title('Quien manda en la energia mundial? Cantidad vs Potencia')
st.write('Dashboard Tarea 3 - Global Power Plant Database (WRI) - Jose Javier Piamba Guetoto - Grupo 28')

@st.cache_data
def cargar():
    url='https://wri-dataportal-prod.s3.amazonaws.com/manual/global_power_plant_database_v_1_3.zip'
    if not os.path.exists('global_power_plant_database.csv'):
        urllib.request.urlretrieve(url,'gppd.zip')
        z=zipfile.ZipFile('gppd.zip'); z.extractall('.')
    df=pd.read_csv('global_power_plant_database.csv', low_memory=False)
    return df

df=cargar()

st.sidebar.header('Filtros')
combustibles = sorted(df['primary_fuel'].dropna().unique().tolist())
sel_fuel = st.sidebar.multiselect('Combustible principal', combustibles, default=combustibles)
cap_max = int(df['capacity_mw'].max())
cap_rango = st.sidebar.slider('Capacidad instalada (MW)', 0, cap_max, (0, 2000))
anio_rango = st.sidebar.slider('Ano de puesta en marcha', 1896, 2020, (1990, 2020))

df_f = df[(df['primary_fuel'].isin(sel_fuel)) & (df['capacity_mw']>=cap_rango[0]) & (df['capacity_mw']<=cap_rango[1]) & (df['commissioning_year']>=anio_rango[0]) & (df['commissioning_year']<=anio_rango[1])]

st.header('1. Exploracion de datos')
c1,c2,c3,c4 = st.columns(4)
c1.metric('Plantas filtradas', f"{len(df_f):,}")
c2.metric('Media capacidad (MW)', f"{df_f['capacity_mw'].mean():.1f}")
c3.metric('Desv. estandar (MW)', f"{df_f['capacity_mw'].std():.1f}")
c4.metric('Capacidad total (MW)', f"{df_f['capacity_mw'].sum():,.0f}")
st.dataframe(df_f[['country_long','name','primary_fuel','capacity_mw','commissioning_year','estimated_generation_gwh_2017']].head(100))

st.header('2. Visualizaciones')
fig1, ax1 = plt.subplots(figsize=(9,4))
df_f['primary_fuel'].value_counts().plot(kind='bar', color='teal', ax=ax1)
ax1.set_title('N plantas por combustible (segun filtros)'); ax1.set_ylabel('N plantas')
plt.xticks(rotation=45); st.pyplot(fig1)

fig2, ax2 = plt.subplots(figsize=(9,4))
cap = df_f.groupby('primary_fuel')['capacity_mw'].sum().sort_values(ascending=False)
cap.plot(kind='pie', autopct='%1.1f%%', ax=ax2); ax2.set_title('Capacidad total por combustible'); ax2.set_ylabel('')
st.pyplot(fig2)

fig3, ax3 = plt.subplots(figsize=(8,5))
ax3.scatter(df_f['capacity_mw'], df_f['estimated_generation_gwh_2017'], alpha=0.2, s=10)
ax3.set_xscale('log'); ax3.set_yscale('log')
ax3.set_xlabel('Capacidad MW (log)'); ax3.set_ylabel('Generacion estimada GWh 2017 (log)')
ax3.set_title('Capacidad vs Generacion'); st.pyplot(fig3)

st.header('3. Validacion estadistica')
corr = df_f[['capacity_mw','estimated_generation_gwh_2017']].corr().iloc[0,1]
st.write(f'Correlacion entre capacidad y generacion estimada: {corr:.2f}')
solar = df_f[df_f['primary_fuel']=='Solar']['capacity_mw'].dropna()
hydro = df_f[df_f['primary_fuel']=='Hydro']['capacity_mw'].dropna()
if len(solar)>1 and len(hydro)>1:
    t,p = stats.ttest_ind(solar, hydro, equal_var=False)
    st.write(f'Prueba t Solar vs Hydro: t = {t:.2f}, p = {p:.4f}')
st.info('En palabras sencillas: Cuando una planta tiene mas capacidad instalada, casi siempre tambien genera mas energia. No es casualidad, la relacion es muy fuerte (0.95 de 1). Y las plantas Solar y Hydro NO son iguales en tamano: las Hydro son en promedio mucho mas grandes. Por eso tener muchas plantas solares no significa tener mas energia.')

st.header('4. Hallazgos para quien toma decisiones')
st.write('1. No confunda cantidad con potencia. Solar tiene mas plantas (10.665) pero Coal tiene mas capacidad total.')
st.write('2. Lo que importa es la capacidad. Una planta grande de carbon o nuclear vale por cientos de solares pequenas.')
st.write('3. Para invertir, mire capacidad y generacion, no solo numero de plantas.')
st.caption('Fuente: World Resources Institute, Global Power Plant Database v1.3.0 - Tarea 3 Grupo 28')
