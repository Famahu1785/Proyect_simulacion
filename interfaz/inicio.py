import streamlit as st
from database import almacen


def cambiar_pagina(pagina):
    st.session_state.pagina = pagina


def mostrar_tarjeta(icono, titulo, descripcion, pagina):

    st.markdown(
        f"""
        <div class="tarjeta">
            <div class="tarjeta-icono">{icono}</div>
            <div class="tarjeta-titulo">{titulo}</div>
            <div class="tarjeta-descripcion">
                {descripcion}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.button(
        f"Abrir {titulo}",
        key=f"inicio_{pagina}",
        use_container_width=True,
        on_click=cambiar_pagina,
        args=(pagina,)
    )


def mostrar_inicio():

    st.markdown(
        """
        <div class="hero">
            <div style="font-size: 55px;">🧠</div>

            <div class="hero-titulo">
                ¿Qué quieres aprender hoy?
            </div>

            <div class="hero-descripcion">
                Tu tutor matemático local para
                simulación y computación numérica.
                <br>
                Aprende, practica, resuelve y visualiza.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    columna1, columna2 = st.columns(2)

    with columna1:

        mostrar_tarjeta(
            "💬",
            "Resolver ejercicios",
            "Resuelve ejercicios matemáticos, problemas "
            "prácticos y consultas conceptuales mediante "
            "explicaciones directas o guiadas.",
            "Resolver ejercicios"
        )

    with columna2:

        mostrar_tarjeta(
            "🎓",
            "Repasar y practicar",
            "Refuerza tus conocimientos, estudia conceptos "
            "y practica con ejercicios adaptados a tu nivel.",
            "Repasar y practicar"
        )

    st.write("")

    columna3, columna4 = st.columns(2)

    with columna3:

        mostrar_tarjeta(
            "🧮",
            "Calculadora numérica",
            "Aplica métodos numéricos, analiza errores "
            "y genera tablas de procedimientos.",
            "Calculadora numérica"
        )

    with columna4:

        mostrar_tarjeta(
            "📊",
            "Visualizador 2D y 3D",
            "Explora funciones, superficies, trayectorias "
            "y modelos matemáticos interactivos.",
            "Visualizador 2D y 3D"
        )

    st.divider()

    recientes=almacen.listar_historial(5)
    st.subheader("Actividad reciente")
    if recientes:
        for item in recientes[:3]:
            st.caption(f"{item['fecha']} · {item['metodo']} · {item['consulta'][:65]}")
    else:
        st.caption("Tus ejercicios resueltos aparecerán aquí.")

    st.divider()

    st.subheader("📚 Material de apoyo")

    st.write(
        "Utiliza los documentos, talleres y apuntes de "
        "tu profesor para personalizar tu aprendizaje."
    )

    st.button(
        "Agregar material académico",
        use_container_width=True,
        on_click=cambiar_pagina,
        args=("Material de apoyo",)
    )

    st.divider()

    st.markdown(
        """
        <div class="numlab-footer">
            NumLab · Universidad del Valle
            <br>
            Ingeniería de Sistemas
            <br>
            Simulación y Computación Numérica
        </div>
        """,
        unsafe_allow_html=True
    )
