import math
import streamlit as st
import pandas as pd

from asistente.motor_local import resolver_local
from interfaz.aritmetica_chat import mostrar_aritmetica

from asistente.resolucion import (
    construir_pasos_biseccion
)

from asistente.comprension import (
    inicializar_comprension,
    reiniciar_comprension,
    registrar_conocimiento,
    solicitar_otra_explicacion,
    avanzar_paso
)

from modelado.graficas_2d import (
    graficar_biseccion
)


# ==========================================
# ESTADO DE LA CONVERSACIÓN
# ==========================================

def inicializar_chat():

    valores = {
        "mensajes": [],
        "modalidad": "Solución directa",
        "motor": "Automático",
        "ejercicio_actual": None,
        "modalidad_ejercicio": None,
        "pasos": [],
        "id_ejercicio": 0,
        "solucion_completa": False
    }

    for clave, valor in valores.items():

        if clave not in st.session_state:

            st.session_state[clave] = valor

    inicializar_comprension()


# ==========================================
# NUEVA CONVERSACIÓN
# ==========================================

def nueva_conversacion():

    inicializar_chat()

    st.session_state.mensajes = []

    st.session_state.ejercicio_actual = None

    st.session_state.modalidad_ejercicio = None

    st.session_state.pasos = []

    st.session_state.solucion_completa = False

    st.session_state.id_ejercicio += 1

    reiniciar_comprension()


# ==========================================
# MOSTRAR SOLUCIÓN COMPLETA
# ==========================================

def activar_solucion_completa():

    st.session_state.solucion_completa = True

    st.session_state.ejercicio_finalizado = True


# ==========================================
# PROCESAMIENTO DE CONSULTAS
# ==========================================

def procesar_consulta(consulta):

    inicializar_chat()

    st.session_state.mensajes.append({
        "role": "user",
        "content": consulta
    })

    st.session_state.ejercicio_actual = None

    st.session_state.modalidad_ejercicio = None

    st.session_state.pasos = []

    st.session_state.solucion_completa = False

    st.session_state.id_ejercicio += 1

    reiniciar_comprension()

    # Verificar el motor seleccionado

    if st.session_state.motor == "IA":

        st.session_state.mensajes.append({
            "role": "assistant",
            "content": (
                "### Motor de inteligencia artificial\n\n"

                "El motor de IA todavía no está conectado.\n\n"

                "Por ahora puedes utilizar el motor "
                "local o automático."
            )
        })

        return

    # Resolver mediante el motor local

    resultado = resolver_local(consulta)

    if not resultado["exito"]:

        st.session_state.mensajes.append({
            "role": "assistant",
            "content": (
                "### Interpretación del ejercicio\n\n"
                + resultado["mensaje"]
            )
        })

        return

    # Construir el procedimiento matemático

    try:

        metodo = resultado["metodo"]

        if metodo == "biseccion":

            pasos = construir_pasos_biseccion(
                resultado["datos"],
                resultado["resultado"]
            )

            nombre_metodo = "Método de bisección"

        elif metodo == "aritmetica":

            pasos = resultado["resultado"]["pasos"]

            nombre_metodo = "Operaciones aritméticas"

        else:

            raise ValueError(
                "El método todavía no dispone de una interfaz de aprendizaje."
            )

    except Exception as error:

        st.session_state.mensajes.append({
            "role": "assistant",
            "content": (
                "### Error al construir la solución\n\n"
                f"No fue posible generar el procedimiento: "
                f"{error}"
            )
        })

        return

    st.session_state.ejercicio_actual = resultado

    st.session_state.modalidad_ejercicio = (
        st.session_state.modalidad
    )

    st.session_state.pasos = pasos

    st.session_state.mensajes.append({
        "role": "assistant",
        "content": (
            "### Ejercicio identificado\n\n"

            f"**Tema:** {nombre_metodo}.\n\n"

            "**Motor utilizado:** Python local.\n\n"

            f"**Modalidad:** "
            f"{st.session_state.modalidad}.\n\n"

            "Vamos a desarrollar el ejercicio "
            "paso a paso."
        )
    })


# ==========================================
# HISTORIAL DE MENSAJES
# ==========================================

def mostrar_mensajes():

    for mensaje in st.session_state.mensajes:

        with st.chat_message(mensaje["role"]):

            st.markdown(mensaje["content"])


# ==========================================
# REPRESENTACIÓN GRÁFICA
# ==========================================

def mostrar_grafica(
    ejercicio,
    mostrar_raiz=False,
    clave="grafica"
):

    try:

        figura = graficar_biseccion(
            ejercicio["datos"]["funcion"],
            ejercicio["resultado"],
            mostrar_raiz=mostrar_raiz
        )

        st.plotly_chart(
            figura,
            use_container_width=True,
            key=clave
        )

    except Exception as error:

        st.warning(
            "No fue posible generar la gráfica. "
            "El procedimiento matemático puede continuar."
        )

        st.caption(str(error))


# ==========================================
# MOSTRAR FÓRMULAS MATEMÁTICAS
# ==========================================

def mostrar_formulas(formulas):

    for formula in formulas:

        st.latex(formula)


# ==========================================
# MOSTRAR EXPLICACIÓN CONCEPTUAL
# ==========================================

def mostrar_explicacion(paso):

    st.markdown(
        "### " + paso.get(
            "titulo_explicacion",
            "Explicación del concepto"
        )
    )

    st.markdown(
        paso["explicacion_previa"]
    )

    formulas = paso.get(
        "formulas_previas",
        []
    )

    mostrar_formulas(formulas)


# ==========================================
# MOSTRAR DESARROLLO MATEMÁTICO
# ==========================================

def mostrar_desarrollo(paso):

    st.markdown(
        "### " + paso.get(
            "titulo_desarrollo",
            "Desarrollo matemático"
        )
    )

    mostrar_formulas(
        paso["formulas"]
    )


# ==========================================
# MOSTRAR EXPLICACIÓN ALTERNATIVA
# ==========================================

def mostrar_explicacion_alternativa(paso):

    st.markdown(
        "### " + paso.get(
            "titulo_alternativa",
            "Explicación alternativa"
        )
    )

    st.info(
        paso["alternativa"]
    )


# ==========================================
# VALIDACIÓN DE RESPUESTAS NUMÉRICAS
# ==========================================

def comprobar_respuesta(
    respuesta_usuario,
    paso,
    ejercicio
):

    try:

        respuesta = (
            respuesta_usuario
            .strip()
            .replace(",", ".")
        )

        valor = float(respuesta)

        esperado = float(
            paso["respuesta"]
        )

        if not math.isfinite(valor):

            return False

        titulo = paso["titulo"]

        # El número de iteraciones debe ser entero

        if titulo == "Número de iteraciones":

            return (
                valor.is_integer()
                and valor == esperado
            )

        # Validación de la raíz aproximada

        if titulo == "Proceso iterativo":

            tolerancia = ejercicio[
                "resultado"
            ]["tolerancia"]

            return math.isclose(
                valor,
                esperado,
                abs_tol=tolerancia,
                rel_tol=0
            )

        # Validación específica de la cota del error

        if titulo == "Verificación del criterio de parada":

            return math.isclose(
                valor,
                esperado,
                rel_tol=0.001,
                abs_tol=0
            )

        # Validación de los demás cálculos

        return math.isclose(
            valor,
            esperado,
            rel_tol=0.000001,
            abs_tol=0.000001
        )

    except (ValueError, TypeError):

        return False


# ==========================================
# REINICIAR VALIDACIÓN
# ==========================================

def reiniciar_validacion():

    st.session_state.respuesta_validada = False

    st.session_state.retroalimentacion = None


# ==========================================
# MOSTRAR PASOS COMPLETADOS
# ==========================================

def mostrar_pasos_completados():

    pasos = st.session_state.pasos

    if st.session_state.ejercicio_finalizado:

        cantidad = len(pasos)

    else:

        cantidad = st.session_state.paso_actual

    if cantidad == 0:

        return

    st.markdown(
        "### Procedimiento desarrollado"
    )

    for indice in range(cantidad):

        paso = pasos[indice]

        with st.expander(
            f"✓ Paso {indice + 1}. {paso['titulo']}"
        ):

            st.markdown(
                paso["contenido"]
            )

            mostrar_explicacion(paso)

            st.divider()

            mostrar_desarrollo(paso)


# ==========================================
# RESULTADO FINAL
# ==========================================

def mostrar_resultado(ejercicio):

    resultado = ejercicio["resultado"]

    st.divider()

    st.subheader("Resultado final del ejercicio")

    if resultado["convergencia"]:

        st.success(
            "El método cumplió el criterio de parada."
        )

    else:

        st.warning(
            "El método no alcanzó la tolerancia "
            "solicitada. Se muestra la última "
            "aproximación obtenida."
        )

    # Indicadores principales

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Raíz aproximada",
            f"{resultado['raiz']:.10f}"
        )

    with col2:

        st.metric(
            "Iteraciones",
            resultado["iteraciones"]
        )

    with col3:

        st.metric(
            "Cota del error",
            f"{resultado['cota_error']:.5e}"
        )

    # --------------------------------------
    # TABLA DE ITERACIONES
    # --------------------------------------

    st.divider()

    st.markdown("### Tabla de iteraciones")

    if resultado["tabla"]:

        st.markdown(
            "En la siguiente tabla se muestran los "
            "intervalos, puntos medios, evaluaciones "
            "de la función y errores calculados "
            "durante el procedimiento."
        )

        tabla = pd.DataFrame(
            resultado["tabla"]
        )

        tabla = tabla.rename(
            columns={
                "n": "Iteración",
                "a": "a",
                "b": "b",
                "p": "Punto medio",
                "f(a)": "f(a)",
                "f(b)": "f(b)",
                "f(p)": "f(p)",
                "error_absoluto": "Error absoluto aprox.",
                "error_relativo": "Error relativo aprox.",
                "cota_error": "Cota del error"
            }
        )

        st.dataframe(
            tabla,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Descargar tabla de iteraciones",
            data=tabla.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="iteraciones_biseccion.csv",
            mime="text/csv",
            key=(
                f"descargar_"
                f"{st.session_state.id_ejercicio}"
            )
        )

    else:

        st.info(
            "No fue necesario realizar iteraciones "
            "porque se encontró una raíz "
            "en un extremo del intervalo."
        )

    # --------------------------------------
    # GRÁFICA FINAL
    # --------------------------------------

    st.divider()

    st.markdown(
        "### Representación gráfica de la solución"
    )

    st.markdown(
        "La gráfica permite observar el comportamiento "
        "de la función y la ubicación de la raíz "
        "aproximada dentro del intervalo."
    )

    mostrar_grafica(
        ejercicio,
        mostrar_raiz=True,
        clave=(
            f"grafica_final_"
            f"{st.session_state.id_ejercicio}"
        )
    )

    # --------------------------------------
    # VERIFICACIÓN DEL ERROR
    # --------------------------------------

    st.divider()

    st.markdown(
        "### Verificación de la cota del error"
    )

    st.latex(
        r"E_{\mathrm{cota}}="
        rf"{resultado['cota_error']:.10g}"
    )

    st.latex(
        rf"\varepsilon="
        rf"{resultado['tolerancia']:.10g}"
    )

    if resultado["convergencia"]:

        st.latex(
            r"E_{\mathrm{cota}}\leq\varepsilon"
        )

        st.markdown(
            "La cota obtenida es menor o igual "
            "a la tolerancia solicitada."
        )

    else:

        st.markdown(
            "La aproximación no alcanzó "
            "la precisión solicitada."
        )

    # --------------------------------------
    # INTERPRETACIÓN FINAL
    # --------------------------------------

    st.divider()

    st.markdown(
        "### Interpretación del resultado"
    )

    st.latex(
        rf"p\approx{resultado['raiz']:.10f}"
    )

    st.markdown(
        f"El método de bisección realizó "
        f"**{resultado['iteraciones']} iteraciones**."
    )

    if resultado["convergencia"]:

        st.markdown(
            "La aproximación satisface el criterio "
            "de parada utilizado por el algoritmo, "
            "bajo el supuesto de continuidad "
            "de la función."
        )

    st.caption(
        "Resultado calculado mediante el motor local "
        "de NumLab, sin utilizar internet."
    )


# ==========================================
# SOLUCIÓN DIRECTA COMPLETA
# ==========================================

def mostrar_solucion_completa(ejercicio):

    st.markdown(
        "## Desarrollo completo del ejercicio"
    )

    for indice, paso in enumerate(
        st.session_state.pasos
    ):

        st.divider()

        st.subheader(
            f"Paso {indice + 1}. {paso['titulo']}"
        )

        st.markdown(
            paso["contenido"]
        )

        mostrar_explicacion(paso)

        mostrar_desarrollo(paso)

    mostrar_resultado(ejercicio)


# ==========================================
# MOSTRAR PREGUNTA GUIADA
# ==========================================

def mostrar_pregunta_guiada(
    paso,
    ejercicio,
    clave
):

    st.markdown(
        "### " + paso.get(
            "titulo_desarrollo",
            "Desarrollo guiado"
        )
    )

    # Proporcionar los datos del problema

    if paso["titulo"] == "Identificación del problema":

        st.latex(
            paso["formulas"][0]
        )

    # Mostrar los datos necesarios para calcular
    # la cota del error de la última iteración

    if paso["titulo"] == (
        "Verificación del criterio de parada"
    ):

        tabla = ejercicio["resultado"]["tabla"]

        if tabla:

            ultima = tabla[-1]

            st.markdown(
                "**Intervalo de la última iteración:**"
            )

            st.latex(
                rf"a_n={ultima['a']:.12g}"
            )

            st.latex(
                rf"b_n={ultima['b']:.12g}"
            )

    st.markdown("#### Pregunta orientadora")

    st.markdown(
        paso["pregunta_guiada"]
    )

    # Pista opcional

    with st.expander("Ver una pista"):

        st.markdown(
            paso["pista"]
        )

    # Preguntas numéricas

    if paso["respuesta"] is not None:

        st.markdown("#### Tu respuesta")

        respuesta = st.text_input(
            "Introduce el resultado de tu cálculo:",
            key=f"respuesta_{clave}",
            on_change=reiniciar_validacion
        )

        st.caption(
            "Puedes utilizar decimales o notación "
            "científica, por ejemplo: 7.63e-6."
        )

        if st.button(
            "Comprobar respuesta",
            key=f"comprobar_{clave}"
        ):

            if not respuesta.strip():

                st.session_state.respuesta_validada = (
                    False
                )

                st.session_state.retroalimentacion = (
                    "Primero escribe una respuesta."
                )

            else:

                correcta = comprobar_respuesta(
                    respuesta,
                    paso,
                    ejercicio
                )

                st.session_state.respuesta_validada = (
                    correcta
                )

                if correcta:

                    st.session_state.retroalimentacion = (
                        "Tu respuesta es correcta. "
                        "Puedes continuar con el "
                        "siguiente paso."
                    )

                else:

                    st.session_state.retroalimentacion = (
                        "La respuesta todavía no es correcta. "
                        "Revisa las operaciones, consulta "
                        "la pista e inténtalo nuevamente."
                    )

        # Retroalimentación

        if st.session_state.retroalimentacion:

            st.markdown(
                "#### Retroalimentación"
            )

            if st.session_state.respuesta_validada:

                st.success(
                    st.session_state.retroalimentacion
                )

            else:

                st.warning(
                    st.session_state.retroalimentacion
                )

    # Preguntas conceptuales

    else:

        st.caption(
            "Reflexiona sobre la pregunta. "
            "Por ahora, las respuestas conceptuales "
            "requieren una comprobación personal."
        )


# ==========================================
# DESARROLLO PASO A PASO
# ==========================================

def mostrar_procedimiento(ejercicio):

    pasos = st.session_state.pasos

    if not pasos:

        return

    modalidad = (
        st.session_state.modalidad_ejercicio
    )

    # Permitir una solución completa únicamente
    # cuando se utiliza la modalidad directa

    if (
        modalidad == "Solución directa"
        and not st.session_state.ejercicio_finalizado
    ):

        st.button(
            "Ver solución directa completa",
            key=(
                f"solucion_completa_"
                f"{st.session_state.id_ejercicio}"
            ),
            on_click=activar_solucion_completa,
            use_container_width=True
        )

    # Solución directa completa

    if st.session_state.solucion_completa:

        mostrar_solucion_completa(ejercicio)

        return

    # Conservar los pasos anteriores

    mostrar_pasos_completados()

    # Ejercicio finalizado

    if st.session_state.ejercicio_finalizado:

        st.progress(1.0)

        mostrar_resultado(ejercicio)

        return

    # Obtener el paso actual

    indice = st.session_state.paso_actual

    paso = pasos[indice]

    clave = (
        f"{st.session_state.id_ejercicio}_{indice}"
    )

    # --------------------------------------
    # PROGRESO DEL EJERCICIO
    # --------------------------------------

    st.divider()

    st.progress(
        indice / len(pasos)
    )

    st.caption(
        f"Paso {indice + 1} de {len(pasos)}"
    )

    st.subheader(
        f"Paso {indice + 1}. {paso['titulo']}"
    )

    st.markdown(
        paso["contenido"]
    )

    # --------------------------------------
    # CONOCIMIENTOS PREVIOS
    # --------------------------------------

    if st.session_state.conocimiento_previo is None:

        st.markdown(
            "### Verificación de conocimientos previos"
        )

        st.markdown(
            f"**{paso['conocimiento']}**"
        )

        col1, col2 = st.columns(2)

        with col1:

            st.button(
                "Sí, ya lo sé",
                key=f"conoce_{clave}",
                on_click=registrar_conocimiento,
                args=(True,),
                use_container_width=True
            )

        with col2:

            st.button(
                "No, explícame",
                key=f"no_conoce_{clave}",
                on_click=registrar_conocimiento,
                args=(False,),
                use_container_width=True
            )

        return

    # --------------------------------------
    # EXPLICACIÓN CONCEPTUAL
    # --------------------------------------

    if st.session_state.conocimiento_previo is False:

        st.divider()

        mostrar_explicacion(paso)

    # --------------------------------------
    # SOLUCIÓN DIRECTA
    # --------------------------------------

    if modalidad == "Solución directa":

        st.divider()

        mostrar_desarrollo(paso)

    # --------------------------------------
    # SOLUCIÓN GUIADA
    # --------------------------------------

    else:

        st.divider()

        mostrar_pregunta_guiada(
            paso,
            ejercicio,
            clave
        )

    # --------------------------------------
    # REPRESENTACIÓN GRÁFICA
    # --------------------------------------

    if paso.get("grafica"):

        # Evitar revelar visualmente la raíz
        # antes de terminar la modalidad guiada

        if modalidad == "Solución directa":

            st.divider()

            st.markdown(
                "### " + paso.get(
                    "titulo_grafica",
                    "Representación gráfica"
                )
            )

            mostrar_grafica(
                ejercicio,
                mostrar_raiz=False,
                clave=f"grafica_{clave}"
            )

        else:

            st.caption(
                "La gráfica completa de la función "
                "se mostrará al finalizar para no "
                "revelar anticipadamente la solución."
            )

    # --------------------------------------
    # EXPLICACIÓN ALTERNATIVA
    # --------------------------------------

    if st.session_state.explicacion_alternativa:

        st.divider()

        mostrar_explicacion_alternativa(paso)

    # --------------------------------------
    # CONTROL DE COMPRENSIÓN
    # --------------------------------------

    st.divider()

    st.markdown(
        "### Verificación de comprensión"
    )

    st.markdown(
        "**¿Comprendiste este paso del procedimiento?**"
    )

    puede_avanzar = (
        modalidad == "Solución directa"
        or paso["respuesta"] is None
        or st.session_state.respuesta_validada
    )

    col1, col2 = st.columns(2)

    with col1:

        st.button(
            "Sí, continuar",
            key=f"continuar_{clave}",
            type="primary",
            disabled=not puede_avanzar,
            on_click=avanzar_paso,
            args=(len(pasos),),
            use_container_width=True
        )

    with col2:

        st.button(
            "No, necesito otra explicación",
            key=f"otra_explicacion_{clave}",
            on_click=solicitar_otra_explicacion,
            use_container_width=True
        )


# ==========================================
# EJEMPLOS DE CONSULTAS
# ==========================================

def mostrar_ejemplos():

    st.markdown("### Ejercicios de ejemplo")

    st.caption("Selecciona un ejercicio para comenzar.")

    ejemplos = [
        (
            "📐 Bisección — Taller 3",
            "Utilice el método de bisección para resolver "
            "f(x) = x - 2^(-x) = 0 en el intervalo [0,1], "
            "con tolerancia de 10^(-5)."
        ),
        (
            "📊 Bisección — Raíz cuadrada",
            "Utilice el método de bisección para resolver "
            "f(x) = x^2 - 5 = 0 en el intervalo [2,3], "
            "con tolerancia de 0.0001."
        ),
        (
            "🧮 Operaciones combinadas",
            "Calcula 8 + 2 * (5^2 - 3)"
        ),
        (
            "√ Raíces cuadradas",
            "Calcula la raíz cuadrada de 144"
        ),
        (
            "📘 Operaciones con fracciones",
            "Calcula 1/2 + 3/4"
        ),
        (
            "📈 Funciones trigonométricas",
            "Calcula sen(pi/2) + cos(0)"
        )
    ]

    columnas = st.columns(2)

    for indice, (titulo, consulta) in enumerate(ejemplos):

        with columnas[indice % 2]:

            if st.button(
                titulo,
                key=f"ejemplo_{indice}",
                use_container_width=True
            ):

                procesar_consulta(consulta)

                st.rerun()


# ==========================================
# INTERFAZ PRINCIPAL DEL CHAT
# ==========================================

def mostrar_chat():

    inicializar_chat()

    st.title("💬 Asistente matemático")

    st.caption(
        "Aprende, comprende y resuelve "
        "ejercicios matemáticos paso a paso."
    )

    # --------------------------------------
    # CONFIGURACIÓN DE LA MODALIDAD
    # --------------------------------------

    col1, col2 = st.columns([4, 1])

    with col1:

        st.radio(
            "Modalidad de resolución:",
            [
                "Solución directa",
                "Solución guiada"
            ],
            horizontal=True,
            key="modalidad"
        )

    with col2:

        st.button(
            "＋ Nuevo chat",
            key="nuevo_chat",
            on_click=nueva_conversacion,
            use_container_width=True
        )

    # --------------------------------------
    # CONFIGURACIÓN DEL MOTOR
    # --------------------------------------

    st.radio(
        "Motor de resolución:",
        [
            "Automático",
            "Local",
            "IA"
        ],
        horizontal=True,
        key="motor"
    )

    if st.session_state.motor == "Local":

        st.success(
            "Motor local disponible. "
            "No requiere conexión a internet."
        )

    elif st.session_state.motor == "IA":

        st.warning(
            "El motor de inteligencia artificial "
            "todavía no está conectado."
        )

    else:

        st.info(
            "Modo automático: se utilizará "
            "el motor local disponible."
        )

    # Informar si la modalidad seleccionada
    # es diferente de la del ejercicio actual

    if st.session_state.ejercicio_actual:

        if (
            st.session_state.modalidad
            != st.session_state.modalidad_ejercicio
        ):

            st.caption(
                "La nueva modalidad se aplicará "
                "al siguiente ejercicio."
            )

    st.divider()

    # --------------------------------------
    # MENSAJE DE BIENVENIDA
    # --------------------------------------

    if not st.session_state.mensajes:

        with st.chat_message("assistant"):

            st.markdown(
                """
                ### ¡Hola! Soy NumLab.

                Tu tutor inteligente de matemáticas,
                simulación y computación numérica.

                ### Temas disponibles

                - Operaciones matemáticas básicas.
                - Operaciones combinadas.
                - Fracciones.
                - Potencias y raíces.
                - Funciones trigonométricas.
                - Logaritmos naturales.
                - Método de bisección.

                ### Modalidades de aprendizaje

                Puedes estudiar el procedimiento completo
                o resolver el ejercicio mediante preguntas y pistas.

                Todas estas funcionalidades están disponibles
                sin conexión a internet.

                **¿Qué quieres aprender hoy?**
                """
            )

        mostrar_ejemplos()

    # --------------------------------------
    # MOSTRAR LA CONVERSACIÓN
    # --------------------------------------

    mostrar_mensajes()

    if st.session_state.ejercicio_actual:

        ejercicio = st.session_state.ejercicio_actual

        with st.chat_message("assistant"):

            if ejercicio["metodo"] == "biseccion":

                mostrar_procedimiento(ejercicio)

            elif ejercicio["metodo"] == "aritmetica":

                mostrar_aritmetica(ejercicio)

    # --------------------------------------
    # ENTRADA DE CONSULTAS
    # --------------------------------------

    consulta = st.chat_input(
        "Escribe tu ejercicio o pregunta matemática..."
    )

    if consulta:

        procesar_consulta(consulta)

        st.rerun()