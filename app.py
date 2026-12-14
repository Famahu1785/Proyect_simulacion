import streamlit as st
from version import __version__

from interfaz.estilos import aplicar_estilos
from interfaz.inicio import mostrar_inicio
from interfaz.chat import mostrar_chat, nueva_conversacion, inicializar_chat
from interfaz.secciones import (
    mostrar_ajustes, mostrar_biblioteca, mostrar_calculadora, mostrar_historial, mostrar_material,
    mostrar_repaso, mostrar_visualizador,
)
from database import almacen
from database.conocimiento import inicializar_conocimiento
from database.conversaciones import inicializar_conversaciones
from utilidades.expresiones import configurar_unidad_angular


# ==========================================
# CONFIGURACIÓN GENERAL
# ==========================================

st.set_page_config(
    page_title="NumLab",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

aplicar_estilos()
almacen.inicializar()
inicializar_conocimiento()
inicializar_conversaciones()


# ==========================================
# ESTADO DE LA APLICACIÓN
# ==========================================

if "pagina" not in st.session_state:
    st.session_state.pagina = "Inicio"

_preferencias = almacen.obtener_preferencias()
configurar_unidad_angular(_preferencias.get("unidad_angular", "Radianes"))
_tema = _preferencias.get("tema", "Oscuro")
_tamano = {"Pequeño": "14px", "Normal": "16px", "Grande": "18px", "Muy grande": "20px"}.get(_preferencias.get("tamano", "Normal"), "16px")
_formula = {"Pequeña": "1em", "Normal": "1.2em", "Grande": "1.45em", "Muy grande": "1.7em"}.get(_preferencias.get("formula", "Normal"), "1.2em")
_acento = {"Índigo": "#818CF8", "Azul": "#38BDF8", "Turquesa": "#2DD4BF"}.get(_preferencias.get("acento", "Índigo"), "#818CF8")
_espaciado = {"Compacto": "1.35", "Cómodo": "1.6", "Amplio": "1.85"}.get(_preferencias.get("espaciado", "Cómodo"), "1.6")
st.markdown(f"<style>:root{{--primary-color:{_acento}}} .stMarkdown{{line-height:{_espaciado}}} .katex{{font-size:{_formula}!important}} :focus-visible{{outline:3px solid #FACC15!important;outline-offset:2px!important}}</style>", unsafe_allow_html=True)
if _tema == "Claro":
    st.markdown("<style>[data-testid='stAppViewContainer']{background:#f8fafc;color:#0f172a}[data-testid='stSidebar']{background:#e2e8f0} .stMarkdown{font-size:" + _tamano + "}.hero-titulo,.tarjeta-titulo{color:#0f172a!important}.hero-descripcion,.tarjeta-descripcion{color:#334155!important}.tarjeta{background:#fff;border-color:#cbd5e1}</style>", unsafe_allow_html=True)
elif _tema == "Alto contraste" or _preferencias.get("contraste"):
    st.markdown("<style>*{color:#fff!important} [data-testid='stAppViewContainer'],[data-testid='stSidebar']{background:#000!important} button{border:2px solid #ff0!important}</style>", unsafe_allow_html=True)
else:
    st.markdown(f"<style>.stMarkdown{{font-size:{_tamano}}}</style>", unsafe_allow_html=True)
if _preferencias.get("reducir_animaciones"):
    st.markdown("<style>*,*::before,*::after{animation-duration:.01ms!important;transition-duration:.01ms!important;scroll-behavior:auto!important}</style>", unsafe_allow_html=True)


def cambiar_pagina(pagina):
    st.session_state.pagina = pagina


def iniciar_nueva_consulta():
    nueva_conversacion()
    st.session_state.pagina = "Resolver ejercicios"


# ==========================================
# MENÚ LATERAL
# ==========================================

with st.sidebar:

    st.markdown(
        """
        <div class="numlab-logo">
            🧠 NumLab
        </div>

        <div class="numlab-subtitulo">
            Tutor matemático local
        </div>
        """,
        unsafe_allow_html=True
    )

    st.button(
    "＋ Nueva consulta",
    use_container_width=True,
    on_click=iniciar_nueva_consulta
)

    st.divider()

    st.caption("ESPACIO DE APRENDIZAJE")

    opciones = {
        "Inicio": "🏠 Inicio",
        "Resolver ejercicios": "💬 Resolver ejercicios",
        "Repasar y practicar": "🎓 Repasar y practicar",
        "Calculadora numérica": "🧮 Calculadora numérica",
        "Visualizador 2D y 3D": "📊 Visualizador 2D y 3D",
        "Material de apoyo": "📚 Material de apoyo",
        "Biblioteca matemática": "📖 Biblioteca matemática",
        "Historial": "🕒 Historial",
        "Ajustes y accesibilidad": "⚙️ Ajustes y accesibilidad",
    }

    for pagina, nombre in opciones.items():

        st.button(
            nombre,
            key=f"menu_{pagina}",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state.pagina == pagina
                else "secondary"
            ),
            on_click=cambiar_pagina,
            args=(pagina,)
        )

    st.divider()

    st.caption("INFORMACIÓN ACADÉMICA")

    st.markdown("**Universidad del Valle**")
    st.caption("Ingeniería de Sistemas")
    st.caption("Simulación y Computación Numérica")

    st.divider()

    st.caption(f"NumLab v{__version__}")
    st.caption("Motor local · IA desactivada")


# ==========================================
# NAVEGACIÓN PRINCIPAL
# ==========================================

pagina_actual = st.session_state.pagina


# Botón general para regresar al inicio
if pagina_actual != "Inicio":

    st.button(
        "← Volver al inicio",
        key="volver_inicio",
        on_click=cambiar_pagina,
        args=("Inicio",)
    )

    st.divider()


if pagina_actual == "Inicio":

    mostrar_inicio()

elif pagina_actual == "Resolver ejercicios":

    mostrar_chat()


elif pagina_actual == "Repasar y practicar":
    mostrar_repaso()


elif pagina_actual == "Calculadora numérica":
    mostrar_calculadora()


elif pagina_actual == "Visualizador 2D y 3D":
    mostrar_visualizador()


elif pagina_actual == "Material de apoyo":
    mostrar_material()

elif pagina_actual == "Biblioteca matemática":
    mostrar_biblioteca()


elif pagina_actual == "Historial":
    mostrar_historial()

elif pagina_actual == "Ajustes y accesibilidad":
    mostrar_ajustes()
