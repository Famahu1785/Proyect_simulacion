import math
import streamlit as st


def inicializar_comprension():

    valores = {
        "paso_actual": 0,
        "conocimiento_previo": None,
        "explicacion_alternativa": False,
        "ejercicio_finalizado": False,
        "respuesta_validada": False,
        "retroalimentacion": None
    }

    for clave, valor in valores.items():

        if clave not in st.session_state:

            st.session_state[clave] = valor


def reiniciar_comprension():

    st.session_state.paso_actual = 0

    st.session_state.conocimiento_previo = None

    st.session_state.explicacion_alternativa = False

    st.session_state.ejercicio_finalizado = False

    st.session_state.respuesta_validada = False

    st.session_state.retroalimentacion = None


def registrar_conocimiento(conoce):

    st.session_state.conocimiento_previo = conoce


def solicitar_otra_explicacion():

    st.session_state.explicacion_alternativa = True


def avanzar_paso(total_pasos):

    siguiente = st.session_state.paso_actual + 1

    if siguiente >= total_pasos:

        st.session_state.ejercicio_finalizado = True

    else:

        st.session_state.paso_actual = siguiente

    st.session_state.conocimiento_previo = None

    st.session_state.explicacion_alternativa = False

    st.session_state.respuesta_validada = False

    st.session_state.retroalimentacion = None


def validar_respuesta(
    respuesta_usuario,
    respuesta_esperada,
    tolerancia=0.00001
):

    try:

        valor = float(
            respuesta_usuario.strip().replace(",", ".")
        )

        correcta = math.isclose(
            valor,
            respuesta_esperada,
            abs_tol=tolerancia,
            rel_tol=0
        )

        return correcta

    except (ValueError, TypeError):

        return False