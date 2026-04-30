import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import uuid
import os
import random
import streamlit.components.v1 as components

# --- CONFIGURACIÓN BASE DE DATOS ---
DB_NAME = "ilusion_v14.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS inventario 
                          (producto TEXT, modelo TEXT, color TEXT, talla TEXT, 
                           stock INTEGER, p_compra REAL, p_venta REAL, imagen TEXT,
                           PRIMARY KEY (producto, modelo, color, talla))''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS ventas 
                          (transaccion_id TEXT, fecha TEXT, hora TEXT, producto TEXT, modelo TEXT, 
                           color TEXT, talla TEXT, cantidad INTEGER, p_venta REAL, total REAL, estado TEXT)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS apartados 
                          (id TEXT, cliente TEXT, fecha TEXT, producto TEXT, modelo TEXT, 
                           color TEXT, talla TEXT, cantidad INTEGER, estado TEXT)''')
        conn.commit()

def run_query(query, params=()):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()

def get_df(query, params=()):
    with sqlite3.connect(DB_NAME) as conn:
        return pd.read_sql_query(query, conn, params=params)

# --- GENERADOR DE 50 DATOS ÚNICOS ---
def cargar_50_datos_unicos():
    prods_base = [
        ("Bra Push Up", "BR-"), ("Panty Encaje", "PT-"), ("Faja Galibo", "FJ-"), 
        ("Pijama Algodón", "PJ-"), ("Baby Doll", "BD-"), ("Deportivo", "SP-"), 
        ("Body Control", "BY-"), ("Bralette", "BL-")
    ]
    colores = ["Negro", "Blanco", "Nude", "Rojo", "Azul", "Rosa", "Vino", "Gris", "Beige", "Lila"]
    tallas = ["CH", "M", "G", "XG", "32B", "34B", "36B", "38B", "34C", "36C"]

    datos_nuevos = []
    intentos = 0
    
    while len(datos_nuevos) < 50 and intentos < 1000:
        tipo, prefijo = random.choice(prods_base)
        modelo = f"{prefijo}{random.randint(100, 999)}"
        color = random.choice(colores)
        talla = random.choice(tallas)
        
        # Validar que esta combinación exacta no exista ya en la lista temporal
        if not any(x[1] == modelo and x[2] == color and x[3] == talla for x in datos_nuevos):
            stock = random.randint(3, 25)
            p_compra = round(random.uniform(80.0, 450.0), 2)
            p_venta = round(p_compra * 1.7, 2) # Margen del 70%
            datos_nuevos.append((tipo, modelo, color, talla, stock, p_compra, p_venta, ""))
        intentos += 1

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.executemany('INSERT OR REPLACE INTO inventario VALUES (?,?,?,?,?,?,?,?)', datos_nuevos)
        conn.commit()

# --- MOTOR DE IMPRESIÓN ---
def ejecutar_impresion(html_content):
    unique_id = str(uuid.uuid4())[:8]
    component_script = f"""
    <div id="ticket-{unique_id}" style="display:none;">{html_content}</div>
    <script>
        (function() {{
            var content = document.getElementById('ticket-{unique_id}').innerHTML;
            var win = window.open('', 'PRINT', 'height=600,width=400');
            win.document.write('<html><head><title>Imprimir</title></head><body>' + content + '</body></html>');
            win.document.close();
            win.focus();
            win.print();
            win.close();
        }})();
    </script>
    """
    components.html(component_script, height=0)

def generar_ticket_html(titulo, id_doc, items, total, cliente=None):
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    rows = "".join([f"<tr><td>{it['modelo']}</td><td align='center'>{it['cantidad']}</td><td align='right'>${it['subtotal']:,.2f}</td></tr>" for it in items])
    return f"""
    <div style="font-family: 'Courier New', monospace; width: 250px; padding: 10px; background: white; color: black; border: 1px solid #ddd;">
        <center><h2 style="margin:0;">ILUSIÓN</h2><p style="font-size:12px; margin:0;">Punto de Venta</p></center>
        <hr>
        <p style="font-size:11px;"><b>{titulo}</b>: #{id_doc}<br><b>Fecha:</b> {fecha}</p>
        {f'<p style="font-size:11px;"><b>Cliente:</b> {cliente}</p>' if cliente else ''}
        <table style="width:100%; font-size:10px;">{rows}</table>
        <hr><h3 align="right">TOTAL: ${total:,.2f}</h3>
    </div>
    """

# --- APP PRINCIPAL ---
st.set_page_config(page_title="Ilusion Pro V14", layout="wide")
init_db()

if 'carrito' not in st.session_state: st.session_state.carrito = []
if 'ticket_a_imprimir' not in st.session_state: st.session_state.ticket_a_imprimir = None

# --- NAVEGACIÓN ---
st.sidebar.title("SISTEMA ILUSION")
menu = ["📦 Inventario", "🛒 Punto de Venta", "📝 Apartados", "📊 Corte de Caja", "📉 Historial", "🛠 Admin", "💾 Respaldos"]
choice = st.sidebar.selectbox("Opciones", menu)

if st.session_state.ticket_a_imprimir:
    ejecutar_impresion(st.session_state.ticket_a_imprimir)
    st.session_state.ticket_a_imprimir = None

# --- SECCIONES ---
if choice == "📦 Inventario":
    st.header("Inventario de Prendas")
    df_inv = get_df("SELECT * FROM inventario")
    if df_inv.empty:
        st.warning("Inventario vacío.")
        if st.button("🚀 Cargar 50 Artículos Diferentes"):
            cargar_50_datos_unicos()
            st.rerun()
    else:
        st.dataframe(df_inv, use_container_width=True)

elif choice == "🛒 Punto de Venta":
    st.header("Nueva Operación")
    df_inv = get_df("SELECT * FROM inventario WHERE stock > 0")
    if not df_inv.empty:
        c1, c2 = st.columns([1, 1])
        with c1:
            mod_sel = st.selectbox("Modelo", sorted(df_inv['modelo'].unique()))
            df_f = df_inv[df_inv['modelo'] == mod_sel]
            col_sel = st.selectbox("Color", sorted(df_f['color'].unique()))
            df_f = df_f[df_f['color'] == col_sel]
            talla_sel = st.selectbox("Talla", sorted(df_f['talla'].unique()))
            item = df_f[df_f['talla'] == talla_sel].iloc[0]
            
            st.info(f"Stock: {item['stock']} | Precio: ${item['p_venta']:,.2f}")
            cant = st.number_input("Cantidad", 1, int(item['stock']))
            
            if st.button("➕ Agregar", use_container_width=True):
                st.session_state.carrito.append({
                    'producto': item['producto'], 'modelo': item['modelo'], 'color': item['color'],
                    'talla': item['talla'], 'cantidad': int(cant), 'precio': float(item['p_venta']), 'subtotal': float(item['p_venta']*cant)
                })
                st.rerun()
            if st.button("🗑️ Limpiar Todo"):
                st.session_state.carrito = []
                st.rerun()

        with c2:
            if st.session_state.carrito:
                st.subheader("Carrito")
                st.table(pd.DataFrame(st.session_state.carrito)[['modelo', 'talla', 'cantidad', 'subtotal']])
                total_v = sum(i['subtotal'] for i in st.session_state.carrito)
                if st.button(f"✅ Cobrar ${total_v:,.2f}", type="primary", use_container_width=True):
                    t_id = str(uuid.uuid4())[:8].upper()
                    for i in st.session_state.carrito:
                        run_query("INSERT INTO ventas VALUES (?,?,?,?,?,?,?,?,?,?,?)", 
                                  (t_id, datetime.now().strftime("%Y-%m-%d"), datetime.now().strftime("%H:%M"), i['producto'], i['modelo'], i['color'], i['talla'], i['cantidad'], i['precio'], i['subtotal'], "COMPLETADA"))
                        run_query("UPDATE inventario SET stock = stock - ? WHERE modelo=? AND color=? AND talla=?", (i['cantidad'], i['modelo'], i['color'], i['talla']))
                    st.session_state.ticket_a_imprimir = generar_ticket_html("TICKET VENTA", t_id, st.session_state.carrito, total_v)
                    st.session_state.carrito = []
                    st.rerun()
    else: st.error("Sin stock disponible.")

elif choice == "📊 Corte de Caja":
    st.header("Análisis de Ventas")
    df_corte = get_df("""SELECT v.*, i.p_compra FROM ventas v 
                         LEFT JOIN inventario i ON v.modelo = i.modelo AND v.color = i.color AND v.talla = i.talla 
                         WHERE v.estado = 'COMPLETADA'""")
    if not df_corte.empty:
        total_v = df_corte['total'].sum()
        total_c = (df_corte['cantidad'] * df_corte['p_compra']).sum()
        st.columns(3)[0].metric("Ventas Totales", f"${total_v:,.2f}")
        st.columns(3)[1].metric("Costo Mercancía", f"${total_c:,.2f}")
        st.columns(3)[2].metric("Utilidad Bruta", f"${total_v - total_c:,.2f}")
        st.dataframe(df_corte, use_container_width=True)
    else: st.info("No hay ventas registradas.")

elif choice == "🛠 Admin":
    st.header("Herramientas de Control")
    if st.button("🔥 Borrar Inventario y cargar 50 nuevos"):
        run_query("DELETE FROM inventario")
        cargar_50_datos_unicos()
        st.success("¡Hecho! 50 artículos totalmente nuevos generados.")
        st.rerun()

elif choice == "💾 Respaldos":
    st.header("Respaldos")
    if os.path.exists(DB_NAME):
        with open(DB_NAME, "rb") as f:
            st.download_button("📥 Descargar Base de Datos", f, f"Ilusion_V14_Backup.db")