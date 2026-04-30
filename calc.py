import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from textblob import TextBlob

# Configuración de la página
st.set_page_config(page_title="Sentimiento Pro Analytics", page_icon="📊")

def analyze_sentiment(text):
    analysis = TextBlob(text)
    # Traducimos si es necesario o analizamos directamente (TextBlob funciona mejor en inglés)
    return analysis.sentiment.polarity

def main():
    st.title("📊 Analizador de Sentimiento Inteligente")
    st.markdown("""
    Esta aplicación analiza el tono emocional de tus textos y genera un reporte visual instantáneo. 
    ¡Ideal para analizar reseñas, tweets o comentarios!
    """)

    # Área de entrada de datos
    with st.sidebar:
        st.header("Configuración")
        st.info("Escribe varias frases separadas por puntos para ver la magia.")
        show_data = st.checkbox("Mostrar tabla de datos brutos", value=True)

    user_input = st.text_area("Introduce el texto a analizar:", 
                              placeholder="Ejemplo: I love this project. It is amazing! But sometimes it is a bit slow.")

    if user_input:
        # Procesamiento
        sentences = user_input.split('.')
        sentences = [s.strip() for s in sentences if len(s.strip()) > 1]
        
        scores = [analyze_sentiment(s) for s in sentences]
        
        df = pd.DataFrame({
            'Frase': sentences,
            'Puntuación': scores
        })

        # Dashboard de métricas
        col1, col2, col3 = st.columns(3)
        avg_score = df['Puntuación'].mean()
        
        with col1:
            st.metric("Sentimiento Promedio", f"{avg_score:.2f}")
        with col2:
            st.metric("Frase más Positiva", f"{df['Puntuación'].max():.2f}")
        with col3:
            st.metric("Frase más Negativa", f"{df['Puntuación'].min():.2f}")

        # Visualización Principal
        st.subheader("Línea de Tiempo del Sentimiento")
        fig, ax = plt.subplots()
        ax.plot(df.index, df['Puntuación'], marker='o', linestyle='-', color='#1f77b4')
        ax.axhline(0, color='red', linestyle='--') # Línea neutral
        ax.set_ylabel("Polaridad (-1 Negativo, 1 Positivo)")
        ax.set_xlabel("Orden de las frases")
        st.pyplot(fig)

        if show_data:
            st.subheader("Desglose del Análisis")
            st.dataframe(df.style.background_gradient(cmap='RdYlGn', subset=['Puntuación']))

    else:
        st.warning("Escribe algo arriba para comenzar el análisis.")

if __name__ == "__main__":
    main()
