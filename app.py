import streamlit as st

from interfaz.estilos import aplicar_estilos
from interfaz.inicio import mostrar_inicio
from interfaz.chat import mostrar_chat, nueva_conversacion, inicializar_chat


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


# ==========================================
# ESTADO DE LA APLICACIÓN
# ==========================================

if "pagina" not in st.session_state:
    st.session_state.pagina = "Inicio"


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
            Tutor matemático inteligente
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
        "Historial": "🕒 Historial"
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

    st.caption("NumLab v0.1.0")
    st.caption("Proyecto en desarrollo")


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

    st.title("🎓 Repasar y practicar")

    st.write("Selecciona el tema que deseas estudiar.")

    temas = [
        "Polinomios de Taylor",
        "Sistemas numéricos",
        "Análisis del error",
        "Aritmética computacional",
        "Método de bisección",
        "Método de Newton-Raphson",
        "Método de la secante",
        "Método de falsa posición",
        "Interpolación de Lagrange",
        "Diferencias divididas de Newton",
        "Otros temas matemáticos"
    ]

    tema = st.selectbox(
        "Simulación y Computación Numérica",
        temas
    )

    if tema == "Otros temas matemáticos":

        st.text_input(
            "¿Qué tema deseas estudiar?",
            placeholder="Derivadas, integrales, seno, coseno..."
        )

    st.radio(
        "Nivel de dificultad:",
        ["Básico", "Intermedio", "Avanzado"],
        horizontal=True
    )

    st.radio(
        "Modalidad de aprendizaje:",
        ["Solución directa", "Solución guiada"],
        horizontal=True
    )

    st.slider(
        "Cantidad de ejercicios:",
        min_value=1,
        max_value=10,
        value=3
    )

    st.button(
        "Iniciar repaso",
        type="primary",
        disabled=True
    )

    st.caption("Generador de ejercicios pendiente de implementación.")


elif pagina_actual == "Calculadora numérica":

    st.title("🧮 Calculadora numérica")

    st.write(
        "Herramienta especializada para aplicar "
        "los métodos numéricos estudiados en clase."
    )

    st.selectbox(
        "Selecciona un método:",
        [
            "Taylor",
            "Conversión de bases",
            "Análisis del error",
            "Bisección",
            "Newton-Raphson",
            "Secante",
            "Falsa posición",
            "Lagrange",
            "Diferencias divididas de Newton"
        ]
    )

    st.info("Módulo pendiente de implementación.")


elif pagina_actual == "Visualizador 2D y 3D":

    st.title("📊 Visualizador matemático")

    st.write(
        "Representa funciones y modelos matemáticos "
        "mediante gráficas interactivas."
    )

    st.radio(
        "Tipo de visualización:",
        ["Gráfica 2D", "Modelo 3D"],
        horizontal=True
    )

    st.info("Motor de visualización pendiente de implementación.")


elif pagina_actual == "Material de apoyo":

    st.title("📚 Material de apoyo")

    st.write(
        "Adjunta los documentos académicos de tu profesor "
        "para utilizarlos durante el aprendizaje."
    )

    archivos = st.file_uploader(
        "Selecciona tus documentos",
        type=["pdf", "txt", "png", "jpg", "jpeg"],
        accept_multiple_files=True
    )

    if archivos:

        st.subheader("Archivos seleccionados")

        for archivo in archivos:
            st.write(f"📄 {archivo.name}")

        st.caption(
            "Los archivos están cargados en la sesión. "
            "Su lectura e integración con la IA todavía "
            "no están implementadas."
        )

    else:

        st.info("Todavía no has seleccionado documentos.")


elif pagina_actual == "Historial":

    st.title("🕒 Historial de consultas")

    st.write(
        "Aquí podrás consultar tus ejercicios, "
        "repasos y sesiones de aprendizaje anteriores."
    )

    st.info("Historial pendiente de implementación.")