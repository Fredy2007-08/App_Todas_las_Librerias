import base64
import io
import math
import os
import re
import sqlite3
from datetime import datetime

import ezdxf
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import pandas as pd
import plotly.graph_objects as go
import scipy.interpolate as interp
import streamlit as st
import sympy as sp
from anastruct import SystemElements
from fpdf import FPDF
from shapely.geometry import Polygon

try:
    from sklearn.linear_model import LinearRegression
    SKLEARN_OK = True
except Exception:
    SKLEARN_OK = False

# =========================================================
# CONFIGURACIÓN DE PÁGINA Y ESTILO VISUAL
# =========================================================
st.set_page_config(
    page_title="CivilSuite Pro | 2T.C Ingeniería Civil",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp { background-color: #0b0f19; color: #f8fafc; }
    h1, h2, h3, h4, p, span, label, .stCaption { color: #f8fafc !important; }
    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #1e293b;
        min-width: 320px !important;
    }
    div[data-testid="metric-container"] {
        background-color: #1e293b;
        border-left: 4px solid #38bdf8;
        padding: 14px;
        border-radius: 8px;
    }
    .stTextArea textarea, .stTextInput input {
        background-color: #0f172a !important;
        color: #f8fafc !important;
        border: 1px solid #334155 !important;
    }
    .step-card {
        background-color: #1e293b;
        border-left: 4px solid #10b981;
        padding: 12px 16px;
        border-radius: 6px;
        margin-bottom: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def cargar_logo_base64():
    posibles_nombres = [
        "logo_Fredy.png",
        "logo_Fredy.jpg",
        "logo_Fredy.jpeg",
        "logo_fredy.png",
        "logo_fredy.jpg",
    ]
    for nombre in posibles_nombres:
        if os.path.exists(nombre):
            ext = "jpeg" if nombre.lower().endswith((".jpg", ".jpeg")) else "png"
            with open(nombre, "rb") as f:
                return base64.b64encode(f.read()).decode(), ext
    return None, None


# =========================================================
# BASE DE DATOS LOCAL SQLITE3 (LIBRO DE OBRA)
# =========================================================
DB_NAME = "libro_obra_civil.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT,
            modulo TEXT,
            descripcion TEXT,
            resultado TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def guardar_registro(modulo, descripcion, resultado):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        "INSERT INTO registros (fecha, modulo, descripcion, resultado) VALUES (?, ?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M"), modulo, descripcion, resultado),
    )
    conn.commit()
    conn.close()


def obtener_registros():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM registros ORDER BY id DESC", conn)
    conn.close()
    return df


init_db()

# =========================================================
# ENCABEZADO CON LOGO DEL INGENIERO FREDY JARA
# =========================================================
logo_b64, logo_ext = cargar_logo_base64()
if logo_b64:
    st.markdown(
        f"""
        <div style="
            width: 100%;
            background-color: #0b0f19;
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid #334155;
            border-left: 5px solid #38bdf8;
            margin-bottom: 18px;
            display: flex;
            justify-content: center;
            align-items: center;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.4);
        ">
            <img src="data:image/{logo_ext};base64,{logo_b64}" style="width: 100%; max-height: 150px; object-fit: contain; display: block;" alt="Desarrollado por Ingeniero Fredy Jara">
        </div>
        """,
        unsafe_allow_html=True,
    )

# =========================================================
# MENÚ LATERAL DESPLEGABLE (POR MÓDULOS EN FILA)
# =========================================================
st.sidebar.title("🏗️ CivilSuite Pro 2T.C")
st.sidebar.caption("Universidad Católica de Cuenca | Ingeniería Civil")
st.sidebar.markdown("---")

opcion = st.sidebar.radio(
    "Seleccione un Módulo:",
    [
        "🏠 Inicio & Arsenal (15 Librerías)",
        "🚀 Cálculo de Problemas de Dinámica",
        "∫ Cálculo Diferencial (Simbólico)",
        "🔺 Análisis Estructural 2D (DCL / Cerchas)",
        "📊 Estadística & Predicción (ML)",
        "📐 Topografía, Predios & Plano CAD",
        "💾 Libro de Obra (SQLite) & PDF",
    ],
)

st.sidebar.markdown("---")
st.sidebar.info(
    "**Autor:** Fredy Alexander Jara Correa\n\n"
    "**Ciclo:** Segundo Ciclo (2T.C)\n\n"
    "**Tecnologías:** 15/15 librerías activas."
)

# =========================================================
# MÓDULO 0: INICIO & ARSENAL TECNOLÓGICO
# =========================================================
if opcion == "🏠 Inicio & Arsenal (15 Librerías)":
    st.title("🏗️ CivilSuite Pro: Suite Integral de Ingeniería Civil")
    st.caption(
        "Plataforma unificada con las 15 librerías del Arsenal del Ingeniero aplicadas a las materias de Segundo Ciclo (2T.C)."
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Librerías Integradas", "15 / 15")
    c2.metric("Módulos Activos", "6 Áreas")
    c3.metric("Exportaciones", "DXF, XLSX, PDF")
    c4.metric("Base de Datos", "SQLite3 (.db)")

    st.markdown("### 🧰 Mapa de Ruta Tecnológico (Implementado en esta App)")
    arsenal = pd.DataFrame(
        [
            {"#": 1, "Librería": "math", "Uso en la App": "Cinemática, trigonometría y raíces exactas."},
            {"#": 2, "Librería": "numpy", "Uso en la App": "Vectores de tiempo, trayectorias y mallas numéricas."},
            {"#": 3, "Librería": "pandas", "Uso en la App": "Tablas de ensayos, presupuestos y registros de obra."},
            {"#": 4, "Librería": "matplotlib", "Uso en la App": "Gráficos 2D, Diagramas de Cuerpo Libre (DCL) y curvas."},
            {"#": 5, "Librería": "plotly", "Uso en la App": "Modelos y trayectorias 3D interactivas en la web."},
            {"#": 6, "Librería": "scipy", "Uso en la App": "Interpolación cúbica y optimización de perfiles."},
            {"#": 7, "Librería": "sympy", "Uso en la App": "Cálculo diferencial simbólico y derivadas exactas."},
            {"#": 8, "Librería": "openpyxl", "Uso en la App": "Generación y descarga de planillas Excel (.xlsx)."},
            {"#": 9, "Librería": "sqlite3", "Uso en la App": "Base de datos local persistente (libro_obra_civil.db)."},
            {"#": 10, "Librería": "fpdf2", "Uso en la App": "Generación automática de informes PDF descargables."},
            {"#": 11, "Librería": "ezdxf", "Uso en la App": "Generación automática de planos CAD (.dxf)."},
            {"#": 12, "Librería": "shapely", "Uso en la App": "Cálculo geométrico de áreas catastrales y perímetros."},
            {"#": 13, "Librería": "anastruct", "Uso en la App": "Análisis estructural 2D de cerchas y pórticos."},
            {"#": 14, "Librería": "scikit-learn", "Uso en la App": "Regresión lineal / Machine Learning para costos y f'c."},
            {"#": 15, "Librería": "streamlit", "Uso en la App": "Interfaz web interactiva con menú desplegable."},
        ]
    )
    st.dataframe(arsenal, use_container_width=True, hide_index=True)

# =========================================================
# MÓDULO 1: DINÁMICA (SOLUCIONADOR PASO A PASO + DCL + 3D)
# =========================================================
elif opcion == "🚀 Cálculo de Problemas de Dinámica":
    st.title("🚀 Solucionador de Problemas de Dinámica & DCL")
    st.caption("Librerías activas: `math` • `numpy` • `matplotlib` • `plotly`")

    st.markdown("### 📝 Escribe tu problema y lo que quieres encontrar")
    enunciado = st.text_area(
        "Enunciado del problema (puedes escribir problemas de resorte vertical, plano inclinado o tiro parabólico):",
        value="Un bloque de 4 kg se deja caer desde el reposo desde una altura h = 1.2 m por encima de un resorte vertical sin masa cuya constante elástica es k = 800 N/m. Despreciando la resistencia del aire (y usando g = 9.8 m/s²), determina: a) La velocidad del bloque justo antes de tocar el resorte.",
        height=105,
    )

    def extraer_valor(patron, texto, defecto):
        m = re.search(patron, texto, re.IGNORECASE)
        if m:
            try:
                return float(m.group(1).replace(",", "."))
            except ValueError:
                return defecto
        return defecto

    texto_lower = enunciado.lower()
    if any(p in texto_lower for p in ["resorte", "elástica", "elastica", "n/m", "comprime"]):
        idx_defecto = 2
    elif any(p in texto_lower for p in ["plano", "inclinado", "rampa", "fricción", "friccion", "rozamiento", "μ", "mu"]):
        idx_defecto = 1
    else:
        idx_defecto = 0

    tipo_problema = st.radio(
        "Tipo de problema detectado / elegido:",
        [
            "🎯 Tiro Parabólico (Proyectiles)",
            "📐 Bloque en Plano Inclinado (Fuerzas y Equilibrio)",
            "🌀 Bloque + Resorte Vertical (Energía y Equilibrio)",
        ],
        index=idx_defecto,
    )

    # ---------------------------------------------------------
    # CASO 1: TIRO PARABÓLICO
    # ---------------------------------------------------------
    if tipo_problema == "🎯 Tiro Parabólico (Proyectiles)":
        v0_det = extraer_valor(r"(\d+(?:[.,]\d+)?)\s*m/s(?!²|\^2|2)", enunciado, 25.0)
        ang_det = extraer_valor(r"(\d+(?:[.,]\d+)?)\s*(?:°|grados|deg)", enunciado, 45.0)
        masa_det = extraer_valor(r"(\d+(?:[.,]\d+)?)\s*kg", enunciado, 10.0)

        col1, col2, col3, col4 = st.columns(4)
        v0 = col1.number_input("Velocidad Inicial v₀ (m/s):", min_value=1.0, value=float(v0_det), step=1.0)
        angulo = col2.slider("Ángulo de lanzamiento θ (°):", min_value=5, max_value=85, value=int(min(max(ang_det, 5), 85)))
        masa = col3.number_input("Masa m (kg):", min_value=0.1, value=float(masa_det), step=0.5)
        g = col4.number_input("Gravedad g (m/s²):", value=9.81, step=0.01)

        rad = math.radians(angulo)
        vx0 = v0 * math.cos(rad)
        vy0 = v0 * math.sin(rad)
        t_subida = vy0 / g
        t_vuelo = 2 * t_subida
        h_max = (vy0**2) / (2 * g)
        alcance = vx0 * t_vuelo
        peso_N = masa * g

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Tiempo de Vuelo", f"{t_vuelo:.2f} s")
        m2.metric("Altura Máxima", f"{h_max:.2f} m")
        m3.metric("Alcance Horizontal", f"{alcance:.2f} m")
        m4.metric("Peso (W = m·g)", f"{peso_N:.2f} N")

        st.markdown("### 🧾 Resolución Paso a Paso")
        st.markdown(
            f"""
            <div class="step-card"><b>Paso 1 — Descomposición de velocidad inicial:</b><br>
            v₀x = v₀ · cos(θ) = {v0} · cos({angulo}°) = <b>{vx0:.2f} m/s</b> (constante en todo el recorrido)<br>
            v₀y = v₀ · sen(θ) = {v0} · sen({angulo}°) = <b>{vy0:.2f} m/s</b></div>
            <div class="step-card"><b>Paso 2 — Punto de Altura Máxima (donde vy = 0 m/s):</b><br>
            Tiempo de subida: t_sub = v₀y / g = {vy0:.2f} / {g} = <b>{t_subida:.2f} s</b><br>
            Altura máxima: H_max = v₀y² / (2·g) = {vy0:.2f}² / (2·{g}) = <b>{h_max:.2f} m</b></div>
            <div class="step-card"><b>Paso 3 — Tiempo total y Alcance horizontal:</b><br>
            Tiempo de vuelo: t_vuelo = 2 · t_sub = <b>{t_vuelo:.2f} s</b><br>
            Alcance: X_max = v₀x · t_vuelo = {vx0:.2f} · {t_vuelo:.2f} = <b>{alcance:.2f} m</b></div>
            <div class="step-card"><b>Paso 4 — Análisis de Equilibrio / DCL en vuelo:</b><br>
            En eje X: ΣFx = 0 (no hay aceleración horizontal, ax = 0 m/s²).<br>
            En eje Y: ΣFy = -W = <b>-{peso_N:.2f} N</b> (única fuerza actuante: gravedad hacia abajo).</div>
            """,
            unsafe_allow_html=True,
        )

        t = np.linspace(0, t_vuelo, 100)
        x = vx0 * t
        y = vy0 * t - 0.5 * g * (t**2)

        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.subheader("📈 Trayectoria 2D y DCL (Matplotlib)")
            fig, ax = plt.subplots(figsize=(6, 4))
            fig.patch.set_facecolor("#0f172a")
            ax.set_facecolor("#0f172a")
            ax.plot(x, y, color="#38bdf8", linewidth=2.5, label="Trayectoria")
            xm, ym = alcance / 2, h_max
            ax.annotate(
                f"W = {peso_N:.1f} N",
                xy=(xm, ym - h_max * 0.28),
                xytext=(xm, ym),
                arrowprops=dict(arrowstyle="->", color="#f43f5e", lw=2.5),
                color="#f43f5e",
                ha="center",
                fontsize=10,
                fontweight="bold",
            )
            ax.annotate(
                f"vx = {vx0:.1f} m/s",
                xy=(xm + alcance * 0.18, ym),
                xytext=(xm, ym),
                arrowprops=dict(arrowstyle="->", color="#10b981", lw=2.5),
                color="#10b981",
                va="bottom",
                fontsize=9,
                fontweight="bold",
            )
            ax.scatter([xm], [ym], color="#facc15", s=90, zorder=5, label="H máx (vy = 0)")
            ax.set_xlabel("Distancia x (m)", color="#f8fafc")
            ax.set_ylabel("Altura y (m)", color="#f8fafc")
            ax.tick_params(colors="#cbd5e1")
            ax.grid(color="#1e293b", linestyle="--")
            ax.legend(facecolor="#1e293b", labelcolor="#f8fafc")
            st.pyplot(fig)

        with col_g2:
            st.subheader("🧊 Simulación 3D Interactiva (Plotly)")
            fig3d = go.Figure(
                data=[
                    go.Scatter3d(
                        x=x,
                        y=np.zeros_like(x),
                        z=y,
                        mode="lines+markers",
                        line=dict(color="#38bdf8", width=6),
                        marker=dict(size=3, color=y, colorscale="Turbo"),
                    )
                ]
            )
            fig3d.update_layout(
                scene=dict(
                    xaxis_title="X (m)",
                    yaxis_title="Y (m)",
                    zaxis_title="Z Altura (m)",
                    bgcolor="#0f172a",
                ),
                paper_bgcolor="#0f172a",
                font=dict(color="#f8fafc"),
                height=380,
                margin=dict(l=0, r=0, t=20, b=0),
            )
            st.plotly_chart(fig3d, use_container_width=True)

        if st.button("💾 Guardar cálculo de Dinámica en Libro de Obra"):
            guardar_registro(
                "Dinámica (Proyectil)",
                f"m={masa}kg, v0={v0} m/s, θ={angulo}°",
                f"Alcance={alcance:.2f} m, Hmax={h_max:.2f} m, W={peso_N:.1f} N",
            )
            st.success("Guardado correctamente en SQLite3.")

    # ---------------------------------------------------------
    # CASO 2: BLOQUE EN PLANO INCLINADO
    # ---------------------------------------------------------
    elif tipo_problema == "📐 Bloque en Plano Inclinado (Fuerzas y Equilibrio)":
        masa_det = extraer_valor(r"(\d+(?:[.,]\d+)?)\s*kg", enunciado, 15.0)
        ang_det = extraer_valor(r"(\d+(?:[.,]\d+)?)\s*(?:°|grados|deg)", enunciado, 30.0)
        mu_det = extraer_valor(r"(?:fricción|friccion|mu|μ)[^\d]*(\d+(?:[.,]\d+)?)", enunciado, 0.25)

        c1, c2, c3, c4 = st.columns(4)
        masa = c1.number_input("Masa del bloque m (kg):", min_value=0.1, value=float(masa_det), step=1.0)
        angulo = c2.slider("Ángulo del plano θ (°):", min_value=5, max_value=75, value=int(min(max(ang_det, 5), 75)))
        mu = c3.number_input("Coef. de fricción μ:", min_value=0.0, max_value=1.5, value=float(min(mu_det, 1.5)), step=0.05)
        g = c4.number_input("Gravedad g (m/s²):", value=9.81, step=0.01)

        rad = math.radians(angulo)
        W = masa * g
        Wx = W * math.sin(rad)
        Wy = W * math.cos(rad)
        N = Wy
        fr_max = mu * N
        f_neta = max(0.0, Wx - fr_max)
        acel = f_neta / masa
        ang_equilibrio = math.degrees(math.atan(mu))

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Normal (N)", f"{N:.2f} N")
        m2.metric("Fricción Máx. (fr)", f"{fr_max:.2f} N")
        m3.metric("Aceleración (a)", f"{acel:.2f} m/s²")
        m4.metric("Ángulo Equilibrio", f"{ang_equilibrio:.2f}°")

        estado = "🟢 EN EQUILIBRIO (No se desliza)" if Wx <= fr_max else "🔴 EN MOVIMIENTO (Desciende acelerando)"
        st.info(f"**Estado del sistema:** {estado} — Porque Wx = {Wx:.2f} N vs fr = {fr_max:.2f} N.")

        st.markdown("### 🧾 Resolución Paso a Paso")
        st.markdown(
            f"""
            <div class="step-card"><b>Paso 1 — Peso y descomposición en ejes inclinados:</b><br>
            W = m · g = {masa} · {g} = <b>{W:.2f} N</b><br>
            Wx = W · sen({angulo}°) = <b>{Wx:.2f} N</b> (empuja hacia abajo por el plano)<br>
            Wy = W · cos({angulo}°) = <b>{Wy:.2f} N</b></div>
            <div class="step-card"><b>Paso 2 — Fuerza Normal y Fricción (ΣFy = 0):</b><br>
            N = Wy = <b>{N:.2f} N</b><br>
            fr = μ · N = {mu} · {N:.2f} = <b>{fr_max:.2f} N</b></div>
            <div class="step-card"><b>Paso 3 — Punto de Equilibrio Crítico (ΣFx = 0):</b><br>
            El bloque está a punto de deslizar cuando tan(θ_eq) = μ → θ_eq = arctan({mu}) = <b>{ang_equilibrio:.2f}°</b></div>
            <div class="step-card"><b>Paso 4 — Segunda Ley de Newton (ΣFx = m·a):</b><br>
            F_neta = Wx - fr = <b>{f_neta:.2f} N</b> → a = F_neta / m = <b>{acel:.2f} m/s²</b></div>
            """,
            unsafe_allow_html=True,
        )

        fig_dcl, ax = plt.subplots(figsize=(6.5, 4.2))
        fig_dcl.patch.set_facecolor("#0f172a")
        ax.set_facecolor("#0f172a")
        base = 5.0
        altura = base * math.tan(rad)
        ax.plot([0, base, 0, 0], [0, 0, altura, 0], color="#38bdf8", lw=2.5)
        ax.fill([0, base, 0], [0, 0, altura], color="#1e293b", alpha=0.6)
        bx = base * 0.45
        by = altura * (1 - 0.45)
        ax.annotate(f"W = {W:.1f} N", xy=(bx, by - 1.3), xytext=(bx, by),
                    arrowprops=dict(arrowstyle="->", color="#f43f5e", lw=2.5), color="#f43f5e", ha="center", fontweight="bold")
        nx = bx + 1.1 * math.sin(rad)
        ny = by + 1.1 * math.cos(rad)
        ax.annotate(f"N = {N:.1f} N", xy=(nx, ny), xytext=(bx, by),
                    arrowprops=dict(arrowstyle="->", color="#10b981", lw=2.5), color="#10b981", fontweight="bold")
        fx = bx - 1.0 * math.cos(rad)
        fy = by + 1.0 * math.sin(rad)
        ax.annotate(f"fr = {fr_max:.1f} N", xy=(fx, fy), xytext=(bx, by),
                    arrowprops=dict(arrowstyle="->", color="#facc15", lw=2.5), color="#facc15", fontweight="bold")
        ax.scatter([bx], [by], color="#f8fafc", s=220, marker="s", zorder=5, label=f"Bloque ({masa} kg)")
        ax.set_title(f"Diagrama de Cuerpo Libre (DCL) — θ = {angulo}°", color="#f8fafc")
        ax.set_aspect("equal")
        ax.tick_params(colors="#cbd5e1")
        ax.grid(color="#1e293b", linestyle="--")
        ax.legend(facecolor="#1e293b", labelcolor="#f8fafc")
        st.pyplot(fig_dcl)

        if st.button("💾 Guardar cálculo de Plano Inclinado en Libro de Obra"):
            guardar_registro(
                "Dinámica (Plano Inclinado)",
                f"m={masa}kg, θ={angulo}°, μ={mu}",
                f"N={N:.1f} N, a={acel:.2f} m/s², θ_eq={ang_equilibrio:.1f}°",
            )
            st.success("Guardado correctamente en SQLite3.")

    # ---------------------------------------------------------
    # CASO 3: BLOQUE + RESORTE VERTICAL (ENERGÍA Y EQUILIBRIO)
    # ---------------------------------------------------------
    else:
        masa_det = extraer_valor(r"(\d+(?:[.,]\d+)?)\s*kg", enunciado, 4.0)
        h_det = extraer_valor(r"(?:h\s*=\s*|altura[^\d]*)(\d+(?:[.,]\d+)?)\s*m", enunciado, 1.2)
        k_det = extraer_valor(r"(?:k\s*=\s*|constante[^\d]*)(\d+(?:[.,]\d+)?)\s*N/m", enunciado, 800.0)
        g_det = extraer_valor(r"g\s*=\s*(\d+(?:[.,]\d+)?)", enunciado, 9.8)

        c1, c2, c3, c4 = st.columns(4)
        masa = c1.number_input("Masa del bloque m (kg):", min_value=0.1, value=float(masa_det), step=0.5)
        h = c2.number_input("Altura sobre el resorte h (m):", min_value=0.0, value=float(h_det), step=0.1)
        k = c3.number_input("Constante del resorte k (N/m):", min_value=1.0, value=float(k_det), step=10.0)
        g = c4.number_input("Gravedad g (m/s²):", min_value=1.0, value=float(g_det), step=0.1)

        W = masa * g
        v_impacto = math.sqrt(2 * g * h)
        x_eq = W / k
        # Ecuación cuadrática de energía: 0.5*k*x^2 - m*g*x - m*g*h = 0
        a_q = 0.5 * k
        b_q = -W
        c_q = -W * h
        disc = b_q**2 - 4 * a_q * c_q
        x_max = (-b_q + math.sqrt(disc)) / (2 * a_q)
        fe_max = k * x_max

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Vel. al tocar resorte", f"{v_impacto:.2f} m/s")
        m2.metric("Punto Equilibrio (x_eq)", f"{x_eq*100:.2f} cm")
        m3.metric("Compresión Máx (x_max)", f"{x_max*100:.2f} cm")
        m4.metric("Fuerza Elástica Máx", f"{fe_max:.1f} N")

        st.markdown("### 🧾 Resolución Paso a Paso")
        st.markdown(
            f"""
            <div class="step-card"><b>Paso 1 — Velocidad del bloque justo antes de tocar el resorte (Caída Libre / Energía):</b><br>
            E_p = E_c → m·g·h = ½·m·v² → v = √(2·g·h) = √(2 · {g} · {h}) = <b>{v_impacto:.2f} m/s</b></div>
            <div class="step-card"><b>Paso 2 — Peso y Punto de Equilibrio Estático (ΣFy = 0):</b><br>
            W = m · g = {masa} · {g} = <b>{W:.2f} N</b><br>
            En equilibrio: k · x_eq = W → x_eq = {W:.2f} / {k:.0f} = <b>{x_eq:.4f} m ({x_eq*100:.2f} cm)</b></div>
            <div class="step-card"><b>Paso 3 — Compresión Máxima del Resorte (Conservación de la Energía):</b><br>
            m·g·(h + x) = ½·k·x² → {a_q:.1f}·x² - {W:.2f}·x - {W*h:.2f} = 0<br>
            Resolviendo la ecuación cuadrática: <b>x_max = {x_max:.4f} m ({x_max*100:.2f} cm)</b></div>
            <div class="step-card"><b>Paso 4 — Fuerza Elástica Máxima (Ley de Hooke):</b><br>
            F_e = k · x_max = {k:.0f} · {x_max:.4f} = <b>{fe_max:.2f} N</b> (hacia arriba)</div>
            """,
            unsafe_allow_html=True,
        )

        col_r1, col_r2 = st.columns(2)
        with col_r1:
            st.subheader("📈 Simulación del Bloque y Resorte")
            fig_r, ax_r = plt.subplots(figsize=(5.5, 4.5))
            fig_r.patch.set_facecolor("#0f172a")
            ax_r.set_facecolor("#0f172a")

            # Resorte en forma de zig-zag (en reposo vs comprimido)
            y_base = 0.0
            L0 = 1.0
            # Posición inicial del resorte (izquierda)
            ys_0 = np.linspace(y_base, L0, 15)
            xs_0 = np.array([0.0 if i in (0, 14) else (0.15 if i % 2 == 0 else -0.15) for i in range(15)]) - 0.8
            ax_r.plot(xs_0, ys_0, color="#38bdf8", lw=2.5, label="Resorte sin comprimir")
            ax_r.add_patch(plt.Rectangle((-1.05, L0 + min(h, 1.4)), 0.5, 0.35, color="#facc15"))
            ax_r.text(-0.8, L0 + min(h, 1.4) + 0.45, f"Bloque {masa} kg\n(h={h} m)", color="#f8fafc", ha="center", fontsize=8)

            # Posición comprimida máxima (derecha)
            L_comp = max(0.25, L0 - x_max)
            ys_c = np.linspace(y_base, L_comp, 15)
            xs_c = np.array([0.0 if i in (0, 14) else (0.18 if i % 2 == 0 else -0.18) for i in range(15)]) + 0.8
            ax_r.plot(xs_c, ys_c, color="#f43f5e", lw=2.5, label=f"Compresión máx ({x_max*100:.1f} cm)")
            ax_r.add_patch(plt.Rectangle((0.55, L_comp), 0.5, 0.35, color="#10b981"))
            ax_r.text(0.8, L_comp + 0.45, f"v = 0 m/s\nFe = {fe_max:.0f} N", color="#10b981", ha="center", fontsize=8)

            ax_r.axhline(0, color="#cbd5e1", lw=3)
            ax_r.set_xlim(-1.6, 1.6)
            ax_r.set_ylim(-0.2, L0 + min(h, 1.4) + 0.8)
            ax_r.set_ylabel("Altura relativa (m)", color="#f8fafc")
            ax_r.tick_params(colors="#cbd5e1")
            ax_r.grid(color="#1e293b", linestyle="--")
            ax_r.legend(facecolor="#1e293b", labelcolor="#f8fafc", loc="upper right", fontsize=8)
            st.pyplot(fig_r)

        with col_r2:
            st.subheader("🎯 Diagrama de Cuerpo Libre (DCL)")
            fig_d, ax_d = plt.subplots(figsize=(5.5, 4.5))
            fig_d.patch.set_facecolor("#0f172a")
            ax_d.set_facecolor("#0f172a")
            ax_d.add_patch(plt.Rectangle((-0.4, -0.3), 0.8, 0.6, color="#38bdf8", alpha=0.85))
            ax_d.text(0, 0, f"m = {masa} kg", color="#0f172a", ha="center", va="center", fontweight="bold")
            # Flecha Peso hacia abajo
            ax_d.annotate(f"W = {W:.1f} N", xy=(0, -1.2), xytext=(0, -0.3),
                          arrowprops=dict(arrowstyle="->", color="#f43f5e", lw=3),
                          color="#f43f5e", ha="center", fontsize=11, fontweight="bold")
            # Flecha Fuerza elástica hacia arriba
            ax_d.annotate(f"Fe = k·x_max = {fe_max:.1f} N", xy=(0, 1.3), xytext=(0, 0.3),
                          arrowprops=dict(arrowstyle="->", color="#10b981", lw=3),
                          color="#10b981", ha="center", fontsize=11, fontweight="bold")
            ax_d.set_xlim(-1.5, 1.5)
            ax_d.set_ylim(-1.6, 1.6)
            ax_d.set_title("DCL en la Compresión Máxima", color="#f8fafc")
            ax_d.tick_params(colors="#cbd5e1")
            ax_d.grid(color="#1e293b", linestyle="--")
            st.pyplot(fig_d)

        if st.button("💾 Guardar cálculo de Resorte en Libro de Obra"):
            guardar_registro(
                "Dinámica (Bloque + Resorte)",
                f"m={masa}kg, h={h}m, k={k} N/m",
                f"v={v_impacto:.2f} m/s, x_eq={x_eq*100:.2f} cm, x_max={x_max*100:.2f} cm",
            )
            st.success("Guardado correctamente en SQLite3.")

# =========================================================
# MÓDULO 2: CÁLCULO DIFERENCIAL (USA ^ EN LUGAR DE **)
# =========================================================
elif opcion == "∫ Cálculo Diferencial (Simbólico)":
    st.title("∫ Cálculo Diferencial e Integral Simbólico")
    st.caption("Librerías activas: `sympy` • `numpy` • `matplotlib`")

    st.info(
        "**Regla de escritura sencilla:** Usa **`^`** para potencias (ej: `x^3`), **`*`** para multiplicar (ej: `6*x`), **`/`** para dividir y **`+`** / **`-`** para sumar o restar."
    )

    expr_str = st.text_input("Ingrese la función f(x):", value="x^3 - 6*x^2 + 9*x + 2")
    x_eval = st.number_input("Evaluar en el punto x₀:", value=2.0, step=0.5)

    try:
        expr_python = expr_str.replace("^", "**")
        x_sym = sp.Symbol("x")
        expr = sp.sympify(expr_python)
        deriv = sp.diff(expr, x_sym)
        deriv2 = sp.diff(deriv, x_sym)
        integ = sp.integrate(expr, x_sym)

        c1, c2 = st.columns(2)
        with c1:
            st.latex(rf"f(x) = {sp.latex(expr)}")
            st.latex(rf"f'(x) = {sp.latex(deriv)}")
            st.latex(rf"f''(x) = {sp.latex(deriv2)}")
            st.latex(rf"\int f(x)\,dx = {sp.latex(integ)} + C")

        with c2:
            val_f = float(expr.subs(x_sym, x_eval))
            val_df = float(deriv.subs(x_sym, x_eval))
            st.metric(f"f({x_eval})", f"{val_f:.4f}")
            st.metric(f"Pendiente f'({x_eval})", f"{val_df:.4f}")

        f_num = sp.lambdify(x_sym, expr, "numpy")
        df_num = sp.lambdify(x_sym, deriv, "numpy")
        xs = np.linspace(x_eval - 4, x_eval + 4, 200)

        fig, ax = plt.subplots(figsize=(8, 3.8))
        fig.patch.set_facecolor("#0f172a")
        ax.set_facecolor("#0f172a")
        ax.plot(xs, f_num(xs), color="#38bdf8", lw=2.5, label="f(x)")
        ax.plot(xs, df_num(xs), color="#f43f5e", lw=2, linestyle="--", label="f'(x) Derivada")
        ax.scatter([x_eval], [val_f], color="#10b981", s=80, zorder=5, label=f"Punto ({x_eval}, {val_f:.2f})")
        ax.axhline(0, color="#64748b", lw=1)
        ax.axvline(0, color="#64748b", lw=1)
        ax.tick_params(colors="#cbd5e1")
        ax.grid(color="#1e293b", linestyle="--")
        ax.legend(facecolor="#1e293b", labelcolor="#f8fafc")
        st.pyplot(fig)

    except Exception as e:
        st.error(f"Error al interpretar la función. Revisa que uses ^ para potencias y * para multiplicar. Detalle: {e}")

# =========================================================
# MÓDULO 3: ANÁLISIS ESTRUCTURAL 2D (ANASTRUCT)
# =========================================================
elif opcion == "🔺 Análisis Estructural 2D (DCL / Cerchas)":
    st.title("🔺 Análisis Estructural 2D de Cerchas y Pórticos")
    st.caption("Librerías activas: `anastruct` • `matplotlib`")

    col1, col2, col3 = st.columns(3)
    L_c = col1.number_input("Luz total de la cercha (m):", min_value=2.0, value=6.0, step=1.0)
    H_c = col2.number_input("Altura de la cercha (m):", min_value=1.0, value=2.5, step=0.5)
    P_c = col3.number_input("Carga puntual en la cumbrera P (kN):", min_value=1.0, value=25.0, step=5.0)

    ss = SystemElements()
    ss.add_element(location=[[0, 0], [L_c / 2, H_c]])
    ss.add_element(location=[[L_c / 2, H_c], [L_c, 0]])
    ss.add_element(location=[[0, 0], [L_c, 0]])
    ss.add_support_hinged(node_id=1)
    ss.add_support_roll(node_id=3)
    ss.point_load(node_id=2, Fy=-P_c)
    ss.solve()

    tab1, tab2, tab3 = st.tabs(["📐 Estructura y DCL", "⚡ Fuerzas Axiales", "🔄 Reacciones en Apoyos"])
    with tab1:
        fig_s = ss.show_structure(show=False)
        st.pyplot(fig_s)
    with tab2:
        fig_a = ss.show_axial_force(show=False)
        st.pyplot(fig_a)
    with tab3:
        fig_r = ss.show_reaction_force(show=False)
        st.pyplot(fig_r)

    if st.button("💾 Guardar análisis de Cercha en Libro de Obra"):
        guardar_registro(
            "Estructuras 2D",
            f"Cercha L={L_c}m, H={H_c}m, P={P_c}kN",
            f"Resuelta exitosamente (Ra=Rb={P_c/2:.2f} kN)",
        )
        st.success("Guardado correctamente en SQLite3.")

# =========================================================
# MÓDULO 4: ESTADÍSTICA, INTERPOLACIÓN Y ML
# =========================================================
elif opcion == "📊 Estadística & Predicción (ML)":
    st.title("📊 Estadística, Interpolación y Machine Learning")
    st.caption("Librerías activas: `pandas` • `numpy` • `scipy` • `scikit-learn` • `plotly`")

    st.write("Ensayos de resistencia a compresión del hormigón ($f'_c$ en MPa) según edad (días):")
    df_ensayo = pd.DataFrame(
        {
            "Edad_dias": [3, 7, 14, 21, 28, 45, 60],
            "Resistencia_MPa": [10.5, 16.8, 21.4, 23.9, 25.6, 27.9, 29.1],
        }
    )
    edited_df = st.data_editor(df_ensayo, num_rows="dynamic", use_container_width=True)

    X = edited_df[["Edad_dias"]].values
    y = edited_df["Resistencia_MPa"].values

    dias_pred = st.slider("Predecir resistencia a los (días):", 1, 90, 28)
    f_interp = interp.interp1d(X.flatten(), y, kind="linear", fill_value="extrapolate")
    xs = np.linspace(float(X.min()), float(max(X.max(), dias_pred)), 100)

    if SKLEARN_OK:
        modelo = LinearRegression()
        modelo.fit(X, y)
        pred_mpa = float(modelo.predict([[dias_pred]])[0])
        y_reg = modelo.predict(xs.reshape(-1, 1))
        nombre_reg = "Regresión ML (sklearn)"
    else:
        m_coef, b_coef = np.polyfit(X.flatten(), y, 1)
        pred_mpa = float(m_coef * dias_pred + b_coef)
        y_reg = m_coef * xs + b_coef
        nombre_reg = "Regresión Lineal (numpy)"

    c1, c2, c3 = st.columns(3)
    c1.metric("Media f'c (MPa)", f"{np.mean(y):.2f}")
    c2.metric("Desviación Estándar", f"{np.std(y, ddof=1):.2f}")
    c3.metric(f"Predicción ML ({dias_pred} d)", f"{pred_mpa:.2f} MPa")

    fig_ml = go.Figure()
    fig_ml.add_trace(
        go.Scatter(x=X.flatten(), y=y, mode="markers", name="Ensayos reales", marker=dict(size=10, color="#38bdf8"))
    )
    fig_ml.add_trace(
        go.Scatter(x=xs, y=y_reg, mode="lines", name=nombre_reg, line=dict(color="#f43f5e", dash="dash"))
    )
    fig_ml.add_trace(
        go.Scatter(x=xs, y=f_interp(xs), mode="lines", name="Interpolación (scipy)", line=dict(color="#10b981"))
    )
    fig_ml.update_layout(
        title="Curva de Resistencia del Hormigón",
        xaxis_title="Edad (días)",
        yaxis_title="Resistencia (MPa)",
        paper_bgcolor="#0f172a",
        plot_bgcolor="#0f172a",
        font=dict(color="#f8fafc"),
    )
    st.plotly_chart(fig_ml, use_container_width=True)

# =========================================================
# MÓDULO 5: TOPOGRAFÍA (SHAPELY), PLANO CAD (EZDXF) & EXCEL
# =========================================================
elif opcion == "📐 Topografía, Predios & Plano CAD":
    st.title("📐 Topografía, Áreas Catastrales & Exportación CAD / Excel")
    st.caption("Librerías activas: `shapely` • `ezdxf` • `openpyxl` • `pandas`")

    st.write("Edite los vértices del terreno / zapata (coordenadas X, Y en metros):")
    df_coords = pd.DataFrame(
        {
            "Vertice": ["P1", "P2", "P3", "P4"],
            "X (m)": [0.0, 12.0, 10.5, 0.0],
            "Y (m)": [0.0, 0.0, 8.0, 7.5],
        }
    )
    df_edit = st.data_editor(df_coords, num_rows="dynamic", use_container_width=True)

    pts = list(zip(df_edit["X (m)"].astype(float), df_edit["Y (m)"].astype(float)))
    if len(pts) >= 3:
        poligono = Polygon(pts)
        area = poligono.area
        perimetro = poligono.length

        c1, c2 = st.columns(2)
        c1.metric("Área Catastral (m²)", f"{area:.2f} m²")
        c2.metric("Perímetro Total (m)", f"{perimetro:.2f} m")

        px, py = poligono.exterior.xy
        fig_p, ax_p = plt.subplots(figsize=(6, 4))
        fig_p.patch.set_facecolor("#0f172a")
        ax_p.set_facecolor("#0f172a")
        ax_p.fill(px, py, alpha=0.35, color="#38bdf8")
        ax_p.plot(px, py, color="#38bdf8", lw=2.5, marker="o")
        ax_p.set_title("Polígono del Predio / Lote", color="#f8fafc")
        ax_p.set_aspect("equal")
        ax_p.tick_params(colors="#cbd5e1")
        ax_p.grid(color="#1e293b", linestyle="--")
        st.pyplot(fig_p)

        doc_dxf = ezdxf.new("R2010")
        msp = doc_dxf.modelspace()
        msp.add_lwpolyline(pts, close=True, dxfattribs={"color": 5})
        buf_dxf = io.StringIO()
        doc_dxf.write(buf_dxf)

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Predio"
        ws.append(["Vertice", "X (m)", "Y (m)"])
        for _, row in df_edit.iterrows():
            ws.append([row["Vertice"], row["X (m)"], row["Y (m)"]])
        ws.append([])
        ws.append(["Area Total (m2)", round(area, 2)])
        ws.append(["Perimetro (m)", round(perimetro, 2)])
        buf_xlsx = io.BytesIO()
        wb.save(buf_xlsx)
        buf_xlsx.seek(0)

        col_d1, col_d2 = st.columns(2)
        col_d1.download_button(
            "📥 Descargar Plano AutoCAD (.DXF)",
            data=buf_dxf.getvalue().encode("utf-8"),
            file_name="plano_predio_civilsuite.dxf",
            mime="application/dxf",
        )
        col_d2.download_button(
            "📥 Descargar Planilla Excel (.XLSX)",
            data=buf_xlsx,
            file_name="planilla_predio_civilsuite.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

# =========================================================
# MÓDULO 6: LIBRO DE OBRA (SQLITE3) & MEMORIA PDF (FPDF2)
# =========================================================
elif opcion == "💾 Libro de Obra (SQLite) & PDF":
    st.title("💾 Libro de Obra Digital & Generador de Informe PDF")
    st.caption("Librerías activas: `sqlite3` • `fpdf2` • `pandas`")

    df_reg = obtener_registros()
    st.subheader("📋 Registros Guardados en Base de Datos Local (`libro_obra_civil.db`)")
    if df_reg.empty:
        st.info("Aún no hay registros. Ve a Dinámica o Estructuras 2D y pulsa 'Guardar en Libro de Obra'.")
    else:
        st.dataframe(df_reg, use_container_width=True, hide_index=True)

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "MEMORIA DE CALCULO - CIVILSUITE PRO (2T.C)", ln=True, align="C")
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(
            0,
            8,
            f"Autor: Fredy Alexander Jara Correa | Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            ln=True,
            align="C",
        )
        pdf.ln(8)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, "Resumen de Calculos Registrados:", ln=True)
        pdf.set_font("Helvetica", "", 10)
        for _, r in df_reg.iterrows():
            linea = f"[{r['fecha']}] {r['modulo']} | {r['descripcion']} -> {r['resultado']}"
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(pdf.epw, 7, linea.encode("latin-1", "replace").decode("latin-1"))
            pdf.ln(1)
        pdf_bytes = bytes(pdf.output())
        st.download_button(
            "📄 Descargar Informe PDF Oficial",
            data=pdf_bytes,
            file_name="Memoria_Calculo_CivilSuite_Pro.pdf",
            mime="application/pdf",
        )
