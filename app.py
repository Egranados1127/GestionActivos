import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from core.database import init_db, SessionLocal
import core.crud as crud
from core.models import Asset, Client, Rental, RentalItem
import plotly.express as px
import plotly.graph_objects as go
import os

# ---- CONFIGURACIÓN INICIAL (Mobile-First / Premium) ----
st.set_page_config(
    page_title="Sistema de Alquiler PRO",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Banner Premium con soporte para Logo
logo_path = os.path.join("assets", "logo.png")
if os.path.exists(logo_path):
    st.image(logo_path, width=200)
else:
    st.markdown(
        """
        <div style='background: linear-gradient(135deg, #1e293b, #0f172a); padding: 1.5rem; border-radius: 12px; text-align: center; border: 1px solid #334155;'>
            <h1 style='color: #f8fafc; margin: 0; font-family: "Inter", sans-serif;'>RENT PRO - Control de Activos y Alquileres</h1>
            <p style='color: #94a3b8; margin-top: 0.5rem; font-family: "Inter", sans-serif;'>Software Industrial para Gestión de Inventario y Flujo de Retorno</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Inicializar Base de Datos
init_db()

# ---- ESTILO GLASSMORPHISM OSCURO (UI/UX Profesional) ----
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&display=swap');
    
    /* Configuración Global de Texto */
    html, body, [class*="css"], .stMarkdown, p, span, label, li, small {
        font-family: 'Outfit', sans-serif;
        color: #f8fafc !important;
    }

    .stApp {
        background-color: #0f172a;
        background-image: 
            radial-gradient(at 0% 0%, rgba(59, 130, 246, 0.1) 0px, transparent 50%),
            radial-gradient(at 100% 100%, rgba(30, 58, 138, 0.1) 0px, transparent 50%);
    }

    /* Títulos y Subtítulos */
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff !important;
        font-weight: 700 !important;
    }
    
    /* Etiquetas de Inputs (Labels) */
    .stWidgetLabel label, div[data-testid="stWidgetLabel"] p, label[data-testid="stWidgetLabel"] {
        color: #e2e8f0 !important;
        font-weight: 500 !important;
    }

    /* Input Fields, Selectboxes y TextAreas */
    .stTextInput input, .stNumberInput input, .stSelectbox [data-testid="stSelectbox"], .stTextArea textarea {
        background-color: #1e293b !important;
        color: #f8fafc !important;
        border: 1px solid #334155 !important;
    }

    /* --- FIX FILE UPLOADER (Cargue de Inventario) --- */
    div[data-testid="stFileUploader"] section {
        background-color: #1e293b !important;
        border: 2px dashed #334155 !important;
        color: #f8fafc !important;
        border-radius: 12px;
    }
    div[data-testid="stFileUploader"] section div, div[data-testid="stFileUploader"] section span {
        color: #f8fafc !important;
    }
    div[data-testid="stFileUploader"] button {
        background-color: #3b82f6 !important;
        color: white !important;
        border: none !important;
    }

    /* --- FIX DATAFRAMES Y TABLAS --- */
    .stDataFrame, div[data-testid="stTable"] {
        background-color: #1e293b !important;
        border-radius: 12px;
        border: 1px solid #334155;
    }

    /* Métricas (st.metric) */
    div[data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Cards estilo Glassmorphism Oscuro */
    .metric-card, div[data-testid="metric-container"], .stExpander, .stAlert {
        background: rgba(30, 41, 59, 0.7) !important;
        backdrop-filter: blur(10px);
        border-radius: 16px !important;
        padding: 20px !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1) !important;
    }

    /* Estilo Semáforo para Recolección */
    .status-red { color: #ef4444 !important; font-weight: bold; }
    .status-yellow { color: #f59e0b !important; font-weight: bold; }
    .status-green { color: #10b981 !important; font-weight: bold; }

    /* Botones primarios Premium */
    div.stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
        color: white !important;
        min-height: 48px;
        width: 100%;
        border-radius: 12px;
        font-weight: 600;
        border: none;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        text-transform: uppercase;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(59, 130, 246, 0.4);
    }

    /* Sidebar Fix */
    section[data-testid="stSidebar"] {
        background-color: #111827 !important;
    }
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p, 
    section[data-testid="stSidebar"] label, 
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] h2 {
        color: #ffffff !important;
    }
    
    /* MultiSelect Fix (Salida Alquiler) */
    .stMultiSelect [data-baseweb="tag"] {
        background-color: #3b82f6 !important;
        color: white !important;
    }
    .stMultiSelect [data-baseweb="select"] {
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
    }
    .stMultiSelect span[data-baseweb="tag"] {
        background-color: #3b82f6 !important;
    }
    /* Dropdown del MultiSelect */
    div[data-baseweb="popover"] ul {
        background-color: #1e293b !important;
        border: 1px solid #334155 !important;
    }
    div[data-baseweb="popover"] li {
        color: #ffffff !important;
        background-color: #1e293b !important;
    }
    div[data-baseweb="popover"] li:hover {
        background-color: #334155 !important;
    }
    </style>
""", unsafe_allow_html=True)

# ---- LÓGICA DE NAVEGACIÓN ----
def main():
    if "auth" not in st.session_state:
        st.session_state.auth = False

    with st.sidebar:
        st.markdown("## 🏘️ Menú Principal")
        role = st.selectbox("Acceso:", ["Operario Bodega", "Administrador"])
        
        menu = [
            "📊 Dashboard General",
            "📦 Gestión de Inventario",
            "🤝 Salida de Alquiler",
            "🧩 Dashboard Recolección",
            "👥 Maestro de Clientes"
        ]
        
        if role == "Administrador":
            menu.append("📈 Analítica Avanzada")
            menu.append("⚙️ Configuración Sistema")
            
        choice = st.radio("Módulo:", menu, label_visibility="collapsed")
        
        st.divider()
        st.caption("v1.0.0 | Rental Architecture Pro")

    # ---- ROUTING ----
    if choice == "📊 Dashboard General":
        render_dashboard()
    elif choice == "📦 Gestión de Inventario":
        render_inventory()
    elif choice == "🤝 Salida de Alquiler":
        render_rental_out()
    elif choice == "🧩 Dashboard Recolección":
        render_collection_dashboard()
    elif choice == "👥 Maestro de Clientes":
        render_clients()
    elif choice == "📈 Analítica Avanzada":
        render_analytics()
    elif choice == "⚙️ Configuración Sistema":
        render_settings()

# ---- MÓDULO: DASHBOARD ----
def render_dashboard():
    st.subheader("📊 Dashboard de Operaciones")
    db = SessionLocal()
    try:
        # Métricas principales
        assets = crud.get_all_assets(db)
        rentals_active = db.query(Rental).filter(Rental.status == "ACTIVE").all()
        overdue_count = len([r for r in rentals_active if r.end_date < date.today()])
        
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Activos Totales", sum(a.total_stock for a in assets))
        c2.metric("En Alquiler", sum(a.rented_stock for a in assets))
        c3.metric("Disponibilidad Actual", sum(a.available_stock for a in assets))
        c4.metric("Devoluciones Vencidas", overdue_count, delta_color="inverse", delta=f"{overdue_count} alertas")

        # Gráfico de Mix de Inventario
        cols = st.columns([2, 1])
        with cols[0]:
            st.markdown("#### Distribución de Estados")
            if assets:
                df_viz = pd.DataFrame([{
                    "Estado": "Disponible", "Cantidad": sum(a.available_stock for a in assets), "Color": "#10b981"},
                    {"Estado": "Alquilado", "Cantidad": sum(a.rented_stock for a in assets), "Color": "#3b82f6"},
                    {"Estado": "Mantenimiento", "Cantidad": sum(a.maintenance_stock for a in assets), "Color": "#94a3b8"},
                    {"Estado": "Perdido/Dañado", "Cantidad": sum(a.lost_damaged_stock for a in assets), "Color": "#ef4444"}
                ])
                fig = px.pie(df_viz, values='Cantidad', names='Estado', hole=0.5,
                             color='Estado', color_discrete_map={
                                 'Disponible': '#10b981', 'Alquilado': '#3b82f6', 
                                 'Mantenimiento': '#f59e0b', 'Perdido/Dañado': '#ef4444'
                             })
                fig.update_layout(template="plotly_dark", plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Sin datos para graficar.")
                
        with cols[1]:
            st.markdown("#### Alertas de Hoy")
            hoy = date.today()
            urgents = db.query(Rental).filter(Rental.status == "ACTIVE", Rental.end_date <= hoy).all()
            if urgents:
                for u in urgents:
                    st.warning(f"**Urgente:** {u.client.first_name} debe devolver {len(u.items)} productos hoy.")
            else:
                st.success("No hay retornos críticos hoy.")
    finally:
        db.close()

# ---- MÓDULO: INVENTARIO ----
def render_inventory():
    st.subheader("📦 Gestión de Activos e Inventario")
    
    tabs = st.tabs(["📋 Listado Actual", "📥 Carga Masiva (CSV)", "➕ Nuevo Activo"])
    db = SessionLocal()
    try:
        with tabs[0]:
            assets = crud.get_all_assets(db)
            if assets:
                data = []
                for a in assets:
                    data.append({
                        "SKU": a.sku,
                        "Nombre": a.name,
                        "Total": a.total_stock,
                        "Disponible": a.available_stock,
                        "Alquilado": a.rented_stock,
                        "Mantenimiento": a.maintenance_stock,
                        "Categoría": a.category,
                        "Tarifa/Día": f"${a.daily_rental_rate:,.2f}"
                    })
                df = pd.DataFrame(data)
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info("Inventario vacío.")

        with tabs[1]:
            st.markdown("### Importar desde CSV")
            st.info("Columnas: SKU, Name, TotalStock, DailyRate, Category")
            upl = st.file_uploader("Subir Archivo Inventario", type=["csv"])
            if upl:
                df = pd.read_csv(upl)
                st.dataframe(df.head(3))
                if st.button("🚀 Iniciar Sincronización"):
                    n_new, n_upd = crud.upload_assets_csv(db, df)
                    st.toast(f"Éxito: {n_new} nuevos, {n_upd} actualizados", icon="✅")
                    st.rerun()

        with tabs[2]:
            with st.form("new_asset"):
                c1, c2 = st.columns(2)
                sku = c1.text_input("SKU del Producto")
                name = c2.text_input("Nombre / Descripción")
                stock = c1.number_input("Stock Total Inicial", min_value=1, value=10)
                rate = c2.number_input("Precio de Alquiler por Día ($)", min_value=0.0, step=1000.0)
                cat = st.selectbox("Categoría", ["Andamios", "Herramientas", "Maquinaria Pesada", "Eventos"])
                if st.form_submit_button("🔨 Registrar Activo"):
                    if sku and name:
                        crud.create_asset(db, sku, name, int(stock), rate, cat)
                        st.success("Activo creado correctamente")
                        st.rerun()
    finally:
        db.close()

# ---- MÓDULO: SALIDA ALQUILER (LOGICA DE DISPONIBILIDAD) ----
def render_rental_out():
    st.subheader("🤝 Nueva Orden de Alquiler")
    db = SessionLocal()
    try:
        clients = crud.get_all_clients(db)
        if not clients:
            st.warning("Debes registrar al menos un cliente antes de alquilar.")
            return

        assets = [a for a in crud.get_all_assets(db) if a.available_stock > 0]
        if not assets:
            st.error("No hay stock disponible para alquiler actualmente.")
            return

        with st.container(border=True):
            col_cli, col_fec = st.columns([2, 1])
            c_dict = {f"{c.first_name} {c.last_name} ({c.phone})": c.id for c in clients}
            sel_client_id = c_dict[col_cli.selectbox("Seleccionar Cliente:", list(c_dict.keys()))]
            
            start_date = col_fec.date_input("Fecha de Entrega:", value=date.today())
            rental_days = col_fec.number_input("Días de Alquiler:", min_value=1, value=1)
            
            st.markdown("---")
            st.markdown("#### Selección de Productos")
            
            # Selector de productos multiple (Dinámico)
            a_map = {f"{a.sku} - {a.name} (Stock: {a.available_stock})": a.id for a in assets}
            selected_assets = st.multiselect("Agregar productos al carrito:", list(a_map.keys()))
            
            items_to_rent = []
            if selected_assets:
                for label in selected_assets:
                    a_id = a_map[label]
                    asset_obj = crud.get_asset_by_id(db, a_id)
                    q = st.number_input(f"Cantidad para {asset_obj.sku}:", 1, int(asset_obj.available_stock), key=f"q_{a_id}")
                    items_to_rent.append({'asset_id': a_id, 'quantity': q})
                
                st.markdown("---")
                notes = st.text_area("Notas / Observaciones del Contrato")
                
                if st.button("🚀 CONFIRMAR SALIDA Y DESCONTAR STOCK"):
                    try:
                        rental = crud.create_rental(db, sel_client_id, items_to_rent, start_date, rental_days, notes)
                        st.balloons()
                        st.toast(f"Alquiler registrado para entrega el {start_date}", icon="✅")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
    finally:
        db.close()

# ---- MÓDULO: RECOLECCIÓN INTELIGENTE (LOGÍSTICA RETORNO) ----
def render_collection_dashboard():
    st.subheader("🧩 Dashboard de Recolección (Logística de Retorno)")
    st.markdown("Consolidación de materiales y valores a recoger en los próximos días.")
    
    db = SessionLocal()
    try:
        # --- NUEVA GRÁFICA DE PRÓXIMOS 10 DÍAS ---
        hoy = date.today()
        proximos_10 = [hoy + timedelta(days=i) for i in range(10)]
        
        # Obtener todos los alquileres activos
        all_active = db.query(Rental).filter(Rental.status == "ACTIVE").all()
        
        # --- TABLA RESUMEN DE ENTREGAS PENDIENTES (TOP) ---
        if all_active:
            st.markdown("#### 📋 Clientes con Equipos Pendientes de Retorno")
            resumen_data = []
            for r in all_active:
                dias_venc = (r.end_date - hoy).days
                status_text = "VENCIDO" if dias_venc < 0 else (f"{dias_venc} días" if dias_venc > 0 else "VENCE HOY")
                
                # Cálculo de días reales para cobro acumulado (Corrección solicitada)
                dias_reales = (hoy - r.start_date).days
                if dias_reales <= 0: dias_reales = 1
                valor_acumulado = sum([i.quantity * i.asset.daily_rental_rate * dias_reales for i in r.items])
                
                resumen_data.append({
                    "Cliente": f"{r.client.first_name} {r.client.last_name}",
                    "F. Vencimiento": r.end_date.strftime("%d/%m/%Y"),
                    "Estado": status_text,
                    "Acumulado (Hoy)": f"${valor_acumulado:,.0f}",
                    "Días Uso": f"{dias_reales}",
                    "Equipos": ", ".join([f"{i.quantity} {i.asset.sku}" for i in r.items])
                })
            st.dataframe(pd.DataFrame(resumen_data), use_container_width=True, hide_index=True)
            st.divider()

        # Preparar listas de datos para el gráfico
        dates = [d.strftime("%d/%m") for d in proximos_10]
        quantities = []
        values = []
        for d in proximos_10:
            q_dia = 0
            v_dia = 0
            diarios = [r for r in all_active if r.end_date == d]
            for r in diarios:
                # Calcular duración del alquiler en días
                dias_alquiler = (r.end_date - r.start_date).days
                if dias_alquiler <= 0: dias_alquiler = 1 # Mínimo 1 día
                
                for item in r.items:
                    q_dia += item.quantity
                    # Valor = Cantidad * Tarifa Diaria * Días de Alquiler
                    v_dia += (item.quantity * item.asset.daily_rental_rate * dias_alquiler)
            quantities.append(q_dia)
            values.append(v_dia)

        if sum(quantities) > 0 or sum(values) > 0:
            from plotly.subplots import make_subplots
            
            fig = make_subplots(specs=[[{"secondary_y": True}]])

            fig.add_trace(
                go.Bar(
                    x=dates, 
                    y=quantities, 
                    name="📦 Unidades a Recuperar", 
                    marker_color="#60a5fa", 
                    opacity=0.7,
                    text=[f"{q} und" if q > 0 else "" for q in quantities],
                    textposition='outside',
                    textfont=dict(color="#ffffff")
                ),
                secondary_y=False,
            )

            fig.add_trace(
                go.Scatter(
                    x=dates, 
                    y=values, 
                    name="💰 Valor del Retorno ($)", 
                    mode='lines+markers+text',
                    line=dict(color="#34d399", width=4),
                    marker=dict(size=12, symbol="diamond", line=dict(width=2, color="#ffffff")),
                    text=[f"${v:,.0f}" if v > 0 else "" for v in values],
                    textposition="top center",
                    textfont=dict(color="#34d399", size=11)
                ),
                secondary_y=True,
            )

            fig.update_layout(
                title=dict(
                    text="<b>📊 ANÁLISIS DE RECOLECCIÓN: VOLUMEN VS VALOR</b>",
                    font=dict(color="#ffffff", size=20)
                ),
                template="plotly_dark",
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color="#f8fafc", family="Outfit"),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.1,
                    xanchor="center",
                    x=0.5,
                    font=dict(size=12, color="#ffffff")
                ),
                margin=dict(t=130, b=40, l=50, r=50),
                hovermode="x unified"
            )

            # Configuración de Ejes
            fig.update_yaxes(
                title_text="<b>Unidades (Cantidad)</b>", 
                secondary_y=False, 
                color="#60a5fa", 
                showgrid=True, 
                gridcolor="#334155",
                tickfont=dict(color="#60a5fa")
            )
            fig.update_yaxes(
                title_text="<b>Valor Recolección ($)</b>", 
                secondary_y=True, 
                color="#34d399", 
                showgrid=False,
                tickfont=dict(color="#34d399"),
                tickformat="$,.0f"
            )
            fig.update_xaxes(showgrid=False, tickfont=dict(color="#f8fafc"))
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Sin recolecciones programadas para los próximos 10 días.")

        st.divider()

        st.divider()

        # --- SECCIÓN DE BÚSQUEDA Y RECOLECCIÓN ANTICIPADA ---
        st.markdown("### 🔍 Gestión de Recolección (Anticipada o Manual)")
        st.markdown("Utilice esta sección para procesar retornos incluso si no han llegado a su fecha de vencimiento.")
        
        all_active = db.query(Rental).filter(Rental.status == "ACTIVE").all()
        if all_active:
            r_options = {f"{r.client.first_name} {r.client.last_name} | Vence: {r.end_date.strftime('%d/%m/%Y')} | {len(r.items)} Equipos": r.id for r in all_active}
            selected_label = st.selectbox("Seleccione una orden activa para procesar retorno:", 
                                         ["-- Seleccionar Cliente --"] + list(r_options.keys()))
            
            if selected_label != "-- Seleccionar Cliente --":
                r_id = r_options[selected_label]
                r = db.query(Rental).filter(Rental.id == r_id).first()
                
                # Renderizar formulario de inspección para esta orden específica
                render_inspection_form(db, r)
        else:
            st.info("No hay alquileres activos para recolectar.")

        st.divider()
        st.markdown("### 📅 Programación por Fecha")
        col_f, col_s = st.columns([1, 2])
        filter_date = col_f.date_input("Consultar vencimientos hasta:", value=date.today() + timedelta(days=1))
        
        active_rentals = crud.get_pending_returns(db, filter_date)
        
        if active_rentals:
            # Consolidación de items
            consolidated = {}
            for r in active_rentals:
                for item in r.items:
                    sku = item.asset.sku
                    consolidated[sku] = consolidated.get(sku, 0) + item.quantity
            
            c1, c2 = st.columns([1, 1])
            with c1:
                st.markdown("#### 📦 Materiales a Recoger (Consolidado)")
                df_c = pd.DataFrame([{"SKU": k, "Cantidad": v} for k, v in consolidated.items()])
                st.dataframe(df_c, use_container_width=True, hide_index=True)
            
            with c2:
                st.markdown("#### 🚩 Órdenes Pendientes")
                for r in active_rentals:
                    # Semáforo de urgencia
                    diff = (r.end_date - date.today()).days
                    status_class = "status-green" if diff > 0 else ("status-yellow" if diff == 0 else "status-red")
                    
                    with st.expander(f"🔍 INSPECCIÓN: {r.client.first_name} {r.client.last_name} | {r.end_date.strftime('%d/%m')}"):
                        render_inspection_form(db, r)
        else:
            st.info("No hay recolecciones programadas o vencidas para el filtro seleccionado.")
    finally:
        db.close()

def render_inspection_form(db, r):
    """Componente reutilizable para el formulario de inspección y retorno."""
    hoy = date.today()
    dias_reales = (hoy - r.start_date).days
    if dias_reales <= 0: dias_reales = 1
    
    valor_previsto = sum([i.quantity * i.asset.daily_rental_rate * dias_reales for i in r.items])
    
    st.markdown(f"**Dirección:** {r.client.address}")
    st.markdown(f"**Fecha Inicio:** {r.start_date.strftime('%d/%m/%Y')} | **Días de uso:** {dias_reales}")
    
    st.success(f"💰 **VALOR ESTIMADO A COBRAR: ${valor_previsto:,.0f}**")
    st.markdown("---")
    
    return_details = []
    total_valid = True
    
    for item in r.items:
        st.write(f"📦 **{item.asset.name}** ({item.quantity} unidades alquiladas)")
        c_ok, c_maint, c_lost = st.columns(3)
        
        ok_qty = c_ok.number_input("Buen Estado", 0, item.quantity, item.quantity, key=f"ok_{r.id}_{item.id}")
        maint_qty = c_maint.number_input("Mantenimiento", 0, item.quantity, 0, key=f"maint_{r.id}_{item.id}")
        lost_qty = c_lost.number_input("Perdido/Dañado", 0, item.quantity, 0, key=f"lost_{r.id}_{item.id}")
        
        if (ok_qty + maint_qty + lost_qty) != item.quantity:
            st.error(f"⚠️ La suma debe ser {item.quantity}")
            total_valid = False
        
        return_details.append({
            'item_id': item.id,
            'ok': ok_qty,
            'maint': maint_qty,
            'lost': lost_qty
        })
    
    st.markdown("---")
    col_btn1, col_btn2 = st.columns(2)
    
    if col_btn1.button("✅ PROCESAR RETORNO Y COBRO", key=f"approve_{r.id}", disabled=not total_valid):
        crud.process_detailed_return(db, r.id, return_details)
        st.success("Retorno procesado exitosamente.")
        st.balloons()
        st.rerun()
        
    if col_btn2.button("❌ CANCELAR", key=f"cancel_{r.id}"):
        st.rerun()

# ---- MÓDULO: CLIENTES ----
def render_clients():
    st.subheader("👥 Gestión de Clientes y Fidelización")
    db = SessionLocal()
    try:
        with st.expander("👤 Registrar Nuevo Cliente"):
            with st.form("new_client"):
                c1, c2 = st.columns(2)
                f = c1.text_input("Nombre")
                l = c2.text_input("Apellido")
                p = c1.text_input("Celular/WhatsApp")
                a = c2.text_input("Dirección Entrega")
                if st.form_submit_button("Guardar Cliente"):
                    crud.create_client(db, f, l, p, a)
                    st.success("Cliente guardado")
                    st.rerun()
        
        st.markdown("#### Histórico por Cliente")
        clients = crud.get_all_clients(db)
        if clients:
            sel_c = st.selectbox("Buscar Cliente:", clients, format_func=lambda x: f"{x.first_name} {x.last_name}")
            # Ver historial
            history = db.query(Rental).filter(Rental.client_id == sel_c.id).order_by(Rental.created_at.desc()).all()
            if history:
                data_h = []
                for h in history:
                    data_h.append({
                        "Fecha": h.start_date,
                        "Retorno": h.end_date,
                        "Estado": h.status,
                        "Productos": len(h.items)
                    })
                st.table(pd.DataFrame(data_h))
            else:
                st.info("Sin alquileres previos.")
    finally:
        db.close()

# ---- MÓDULO: ANALÍTICA AVANZADA ----
def render_analytics():
    st.subheader("📈 Analítica Avanzada de Ingresos")
    db = SessionLocal()
    try:
        rentals = crud.get_analytics_revenue(db)
        if not rentals:
            st.info("Aún no hay alquileres finalizados para mostrar analítica de ingresos.")
            return

        # Procesar datos para gráficos
        data = []
        for r in rentals:
            month = r.actual_return_date.strftime("%Y-%m")
            for item in r.items:
                data.append({
                    "Mes": month,
                    "Categoría": item.asset.category,
                    "Ingreso": (item.quantity * item.asset.daily_rental_rate * (r.actual_return_date - r.start_date).days if (r.actual_return_date - r.start_date).days > 0 else (item.quantity * item.asset.daily_rental_rate))
                })
        
        df = pd.DataFrame(data)
        
        # Métricas Top
        total_rev = df["Ingreso"].sum()
        c1, c2, c3 = st.columns(3)
        c1.metric("💰 Ingresos Totales", f"${total_rev:,.0f}")
        c2.metric("📦 Alquileres Cerrados", len(rentals))
        c3.metric("🔝 Categoría Líder", df.groupby("Categoría")["Ingreso"].sum().idxmax())

        st.markdown("---")
        
        # Gráficos
        col_l, col_r = st.columns(2)
        
        with col_l:
            st.markdown("#### Evolución Mensual de Ingresos")
            df_mes = df.groupby("Mes")["Ingreso"].sum().reset_index()
            fig_mes = px.line(df_mes, x="Mes", y="Ingreso", markers=True, 
                             color_discrete_sequence=["#34d399"])
            fig_mes.update_layout(template="plotly_dark", plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_mes, use_container_width=True)

        with col_r:
            st.markdown("#### Ingresos por Categoría")
            df_cat = df.groupby("Categoría")["Ingreso"].sum().reset_index()
            fig_cat = px.pie(df_cat, names="Categoría", values="Ingreso", 
                            color_discrete_sequence=px.colors.sequential.Tealgrn)
            fig_cat.update_layout(template="plotly_dark", plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_cat, use_container_width=True)

    finally:
        db.close()

# ---- CONFIGURACIÓN ----
def render_settings():
    st.subheader("⚙️ Configuración del Sistema")
    st.warning("⚠️ Zona Administrativa")
    
    confirm = st.checkbox("Deseo borrar todos los datos (Reset de Fábrica)")
    if st.button("🔥 REINICIAR SISTEMA"):
        if confirm:
            db = SessionLocal()
            try:
                crud.reset_database(db)
                st.success("Sistema limpio.")
                st.rerun()
            finally:
                db.close()
        else:
            st.error("Debes confirmar la casilla de verificación.")

if __name__ == "__main__":
    main()
