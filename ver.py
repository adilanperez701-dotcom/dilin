import streamlit as st
import pandas as pd

# Configuración estética
st.set_page_config(page_title="Lamborghini Showroom", page_icon="🐂", layout="wide")

# Datos de la concesionaria
def load_data():
    data = {
        "Modelo": ["Revuelto", "Aventador SVJ", "Huracán Sterrato", "Urus Performante", "Countach LPI 800-4"],
        "Motor": ["V12 Híbrido", "V12 Atmosférico", "V10", "V8 Biturbo", "V12 Híbrido"],
        "Potencia (CV)": [1015, 770, 610, 666, 814],
        "0-100 km/h": ["2.5s", "2.8s", "3.4s", "3.3s", "2.8s"],
        "Precio (USD)": [600000, 517000, 270000, 260000, 2600000],
        "Imagen": [
            "https://images.unsplash.com/photo-1679051804961-7667634f1947?q=80&w=800", # Revuelto
            "https://images.unsplash.com/photo-1544636331-e26879cd4d9b?q=80&w=800", # Aventador
            "https://images.unsplash.com/photo-1614162692292-7ac56d7f7f1e?q=80&w=800", # Huracán
            "https://images.unsplash.com/photo-1621135802920-133df287f89c?q=80&w=800", # Urus
            "https://images.unsplash.com/photo-1647453000807-68b32095f68b?q=80&w=800"  # Countach
        ]
    }
    return pd.DataFrame(data)

df = load_data()

# Interfaz de Usuario
st.title("🐂 Lamborghini Virtual Showroom")
st.markdown("---")

# Sidebar para filtros
st.sidebar.header("Filtros de Búsqueda")
precio_max = st.sidebar.slider("Presupuesto Máximo (USD)", 200000, 3000000, 3000000, step=50000)
tipo_motor = st.sidebar.multiselect("Tipo de Motor", df["Motor"].unique(), default=df["Motor"].unique())

# Filtrado de datos
df_filtrado = df[(df["Precio (USD)"] <= precio_max) & (df["Motor"].isin(tipo_motor))]

# Mostrar catálogo en columnas
if not df_filtrado.empty:
    for index, row in df_filtrado.iterrows():
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.image(row["Imagen"], use_container_width=True)
            
        with col2:
            st.subheader(row["Modelo"])
            st.write(f"**Motor:** {row['Motor']}")
            st.write(f"**Potencia:** {row['Potencia (CV)']} CV")
            st.write(f"**Aceleración (0-100):** {row['0-100 km/h']}")
            st.write(f"**Precio estimado:** ${row['Precio (USD)']:,.0f}")
            
            if st.button(f"Solicitar prueba de manejo: {row['Modelo']}", key=row['Modelo']):
                st.success(f"¡Solicitud enviada para el {row['Modelo']}! Un asesor se contactará contigo.")
        
        st.markdown("---")
else:
    st.warning("No hay modelos que coincidan con tu presupuesto o filtros.")

# Sección de métricas rápidas
st.sidebar.markdown("---")
st.sidebar.subheader("Estadísticas del Inventario")
st.sidebar.metric("Modelos Disponibles", len(df_filtrado))
st.sidebar.metric("Precio Promedio", f"${df_filtrado['Precio (USD)'].mean():,.0f}")