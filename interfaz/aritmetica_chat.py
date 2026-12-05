import math
import streamlit as st

from matematicas.aritmetica import resolver_aritmetica

from asistente.comprension import (
    registrar_conocimiento,
    solicitar_otra_explicacion,
    avanzar_paso
)


# ==========================================
# MATERIAL PEDAGÓGICO
# ==========================================

CONCEPTOS = {
    "suma": {
        "pregunta": (
            "¿Sabes cómo funciona la suma?"
        ),

        "pista": (
            "Combina las dos cantidades para "
            "obtener el total."
        ),

        "ejemplo": (
            "Si tienes 3 manzanas y recibes otras 4, "
            "tendrás un total de 7 manzanas."
        ),

        "formula": r"3+4=7"
    },

    "resta": {
        "pregunta": (
            "¿Comprendes cómo funciona la resta?"
        ),

        "pista": (
            "Calcula la diferencia entre "
            "las dos cantidades."
        ),

        "ejemplo": (
            "Si tienes 10 monedas y entregas 4, "
            "te quedan 6 monedas."
        ),

        "formula": r"10-4=6"
    },

    "multiplicación": {
        "pregunta": (
            "¿Sabes de dónde proviene "
            "la multiplicación?"
        ),

        "pista": (
            "Para números enteros positivos, "
            "puedes utilizar una suma repetida."
        ),

        "ejemplo": (
            "Si tienes 3 grupos de 4 elementos, "
            "puedes sumar 4 tres veces."
        ),

        "formula": r"3\times4=4+4+4=12"
    },

    "división": {
        "pregunta": (
            "¿Comprendes cómo funciona la división?"
        ),

        "pista": (
            "Determina el cociente entre "
            "el dividendo y el divisor."
        ),

        "ejemplo": (
            "Si repartimos 12 objetos entre "
            "3 personas, cada una recibe 4."
        ),

        "formula": r"\frac{12}{3}=4"
    },

    "potencia": {
        "pregunta": (
            "¿Sabes qué representan la base "
            "y el exponente de una potencia?"
        ),

        "pista": (
            "Si el exponente es un entero positivo, "
            "multiplica la base por sí misma "
            "la cantidad de veces indicada."
        ),

        "ejemplo": (
            "En una potencia con base 3 y exponente 4, "
            "utilizamos cuatro factores iguales a 3."
        ),

        "formula": r"3^4=3\times3\times3\times3=81"
    },

    "raíz cuadrada": {
        "pregunta": (
            "¿Comprendes qué significa "
            "calcular una raíz cuadrada?"
        ),

        "pista": (
            "Busca un número no negativo que, "
            "al elevarlo al cuadrado, produzca "
            "el número original."
        ),

        "ejemplo": (
            "La raíz cuadrada principal de 64 es 8 "
            "porque 8 elevado al cuadrado es 64."
        ),

        "formula": r"\sqrt{64}=8"
    },

    "valor absoluto": {
        "pregunta": (
            "¿Sabes qué representa "
            "el valor absoluto?"
        ),

        "pista": (
            "Determina la distancia del número "
            "respecto al cero."
        ),

        "ejemplo": (
            "El número -7 está a 7 unidades del cero. "
            "Por eso su valor absoluto es 7."
        ),

        "formula": r"|-7|=7"
    },

    "seno": {
        "pregunta": (
            "¿Conoces la función seno?"
        ),

        "pista": (
            "Recuerda los valores trigonométricos "
            "del círculo unitario. "
            "El ángulo está expresado en radianes."
        ),

        "ejemplo": (
            "El seno corresponde a la coordenada "
            "vertical del punto asociado al ángulo "
            "en el círculo unitario."
        ),

        "formula": r"\sin\left(\frac{\pi}{6}\right)=\frac{1}{2}"
    },

    "coseno": {
        "pregunta": (
            "¿Conoces la función coseno?"
        ),

        "pista": (
            "Utiliza los valores conocidos "
            "del círculo unitario."
        ),

        "ejemplo": (
            "El coseno corresponde a la coordenada "
            "horizontal del punto asociado al ángulo "
            "en el círculo unitario."
        ),

        "formula": r"\cos\left(\frac{\pi}{3}\right)=\frac{1}{2}"
    },

    "tangente": {
        "pregunta": (
            "¿Sabes cómo se obtiene la tangente?"
        ),

        "pista": (
            "Divide el seno entre el coseno, "
            "siempre que el coseno no sea cero."
        ),

        "ejemplo": (
            "La tangente de un ángulo puede "
            "calcularse mediante la relación "
            "entre el seno y el coseno."
        ),

        "formula": (
            r"\tan(\theta)="
            r"\frac{\sin(\theta)}{\cos(\theta)}"
        )
    },

    "logaritmo natural": {
        "pregunta": (
            "¿Comprendes qué representa "
            "el logaritmo natural?"
        ),

        "pista": (
            "Busca el exponente al cual debes "
            "elevar el número e."
        ),

        "ejemplo": (
            "El logaritmo natural es la función "
            "inversa de la exponencial."
        ),

        "formula": r"\ln(e^2)=2"
    },

    "función exponencial": {
        "pregunta": (
            "¿Conoces la función exponencial?"
        ),

        "pista": (
            "Eleva el número e al exponente indicado."
        ),

        "ejemplo": (
            "Todo número positivo elevado "
            "a cero es igual a uno."
        ),

        "formula": r"e^0=1"
    }
}


# ==========================================
# OBTENER EL CONCEPTO DE CADA OPERACIÓN
# ==========================================

def obtener_concepto(paso):

    nombre = paso["titulo"].replace(
        "Resolución de ",
        ""
    ).lower()

    return CONCEPTOS.get(
        nombre,
        {
            "pregunta": (
                "¿Comprendes esta operación matemática?"
            ),

            "pista": (
                "Revisa la propiedad matemática "
                "correspondiente."
            ),

            "ejemplo": paso["explicacion"],

            "formula": None
        }
    )


# ==========================================
# IDENTIFICACIÓN DEL EJERCICIO
# ==========================================

def mostrar_identificacion(resultado):

    st.subheader("Identificación de la operación")

    st.code(
        resultado["expresion"],
        language=None
    )

    st.markdown(
        "El objetivo es resolver la expresión "
        "respetando la jerarquía de operaciones."
    )

    with st.expander(
        "Explicación de la jerarquía de operaciones"
    ):

        st.markdown(
            """
            Las operaciones deben resolverse
            respetando el siguiente orden:

            1. Expresiones dentro de paréntesis.
            2. Potencias y raíces.
            3. Multiplicaciones y divisiones.
            4. Sumas y restas.

            Las multiplicaciones y divisiones
            tienen la misma prioridad.

            Las sumas y restas también tienen
            la misma prioridad.

            Las operaciones del mismo nivel
            se resuelven de izquierda a derecha,
            excepto las potencias encadenadas.
            """
        )

        st.markdown("#### Ejemplo de aplicación")

        st.latex(r"3+2\times4")

        st.latex(r"3+8=11")


# ==========================================
# MOSTRAR EXPLICACIÓN CONCEPTUAL
# ==========================================

def mostrar_explicacion_aritmetica(paso):

    st.markdown(
        "### " + paso["titulo_explicacion"]
    )

    st.markdown(
        paso["explicacion"]
    )


# ==========================================
# MOSTRAR DESARROLLO MATEMÁTICO
# ==========================================

def mostrar_desarrollo_aritmetico(paso):

    st.markdown(
        "### " + paso["titulo_desarrollo"]
    )

    st.latex(
        paso["formula"]
    )


# ==========================================
# MOSTRAR EXPLICACIÓN ALTERNATIVA
# ==========================================

def mostrar_alternativa_aritmetica(paso):

    concepto = obtener_concepto(paso)

    st.markdown(
        "### Explicación alternativa"
    )

    st.info(
        concepto["ejemplo"]
    )

    if concepto["formula"]:

        st.latex(
            concepto["formula"]
        )


# ==========================================
# VALIDAR RESPUESTAS
# ==========================================

def comprobar_respuesta_aritmetica(
    respuesta,
    esperado
):

    try:

        respuesta = (
            respuesta.strip()
            .replace(",", ".")
        )

        if not respuesta:

            return False

        resultado_usuario = resolver_aritmetica(
            respuesta
        )

        # Comparar primero los resultados exactos

        if (
            resultado_usuario["resultado_exacto"]
            == esperado
        ):

            return True

        # Admitir aproximaciones decimales

        resultado_esperado = resolver_aritmetica(
            esperado
        )

        valor_usuario = resultado_usuario[
            "resultado_decimal"
        ]

        valor_esperado = resultado_esperado[
            "resultado_decimal"
        ]

        if not math.isfinite(valor_usuario):

            return False

        if not math.isfinite(valor_esperado):

            return False

        return math.isclose(
            valor_usuario,
            valor_esperado,
            rel_tol=0.000001,
            abs_tol=0.000000001
        )

    except (ValueError, TypeError, OverflowError):

        return False


# ==========================================
# REINICIAR VALIDACIÓN
# ==========================================

def reiniciar_validacion_aritmetica():

    st.session_state.respuesta_validada = False

    st.session_state.retroalimentacion = None


# ==========================================
# PREGUNTA GUIADA
# ==========================================

def mostrar_pregunta_aritmetica(
    paso,
    clave
):

    concepto = obtener_concepto(paso)

    st.markdown(
        "### Pregunta orientadora"
    )

    st.markdown(
        "¿Cuál es el resultado de la "
        "siguiente operación?"
    )

    # Mostrar la operación sin revelar el resultado

    operacion = paso["formula"].split(
        "=",
        1
    )[0]

    st.latex(operacion)

    # Mostrar pista opcional

    with st.expander("Ver una pista"):

        st.markdown(
            concepto["pista"]
        )

    # Entrada de la respuesta

    st.markdown("### Tu respuesta")

    respuesta = st.text_input(
        "Escribe el resultado:",
        key=f"arit_respuesta_{clave}",
        on_change=reiniciar_validacion_aritmetica
    )

    st.caption(
        "Puedes responder utilizando números, "
        "decimales o fracciones."
    )

    if st.button(
        "Comprobar respuesta",
        key=f"arit_comprobar_{clave}"
    ):

        correcta = comprobar_respuesta_aritmetica(
            respuesta,
            paso["resultado"]
        )

        st.session_state.respuesta_validada = (
            correcta
        )

        if not respuesta.strip():

            st.session_state.retroalimentacion = (
                "Primero debes escribir una respuesta."
            )

        elif correcta:

            st.session_state.retroalimentacion = (
                "¡Correcto! Has resuelto "
                "adecuadamente la operación."
            )

        else:

            st.session_state.retroalimentacion = (
                "La respuesta todavía no es correcta. "
                "Revisa las operaciones o solicita "
                "una explicación alternativa."
            )

    # Retroalimentación

    if st.session_state.retroalimentacion:

        st.markdown("### Retroalimentación")

        if st.session_state.respuesta_validada:

            st.success(
                st.session_state.retroalimentacion
            )

            mostrar_desarrollo_aritmetico(paso)

        else:

            st.warning(
                st.session_state.retroalimentacion
            )


# ==========================================
# MOSTRAR PASOS ANTERIORES
# ==========================================

def mostrar_pasos_aritmeticos(
    pasos,
    cantidad
):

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

            mostrar_explicacion_aritmetica(paso)

            mostrar_desarrollo_aritmetico(paso)


# ==========================================
# MOSTRAR RESULTADO FINAL
# ==========================================

def mostrar_resultado_aritmetico(resultado):

    st.divider()

    st.subheader("Resultado final")

    st.success(
        "La expresión matemática fue resuelta."
    )

    st.markdown("### Resultado exacto")

    st.latex(
        resultado["resultado_latex"]
    )

    st.markdown("### Representación decimal")

    valor_decimal = resultado[
        "resultado_decimal"
    ]

    if math.isfinite(valor_decimal):

        st.latex(
            rf"\approx {valor_decimal:.12g}"
        )

    else:

        st.caption(
            "El resultado exacto supera el rango "
            "de representación decimal disponible."
        )

    st.markdown("### Resumen del procedimiento")

    st.markdown(
        f"Se realizaron "
        f"**{resultado['cantidad_pasos']} "
        f"operaciones matemáticas**."
    )

    st.caption(
        "Resultado calculado mediante "
        "el motor local de NumLab, "
        "sin conexión a internet."
    )


# ==========================================
# MOSTRAR SOLUCIÓN COMPLETA
# ==========================================

def mostrar_aritmetica_completa(resultado):

    st.markdown(
        "## Desarrollo completo de la expresión"
    )

    for indice, paso in enumerate(
        resultado["pasos"]
    ):

        st.divider()

        st.subheader(
            f"Paso {indice + 1}. {paso['titulo']}"
        )

        mostrar_explicacion_aritmetica(paso)

        mostrar_desarrollo_aritmetico(paso)

    mostrar_resultado_aritmetico(resultado)


def activar_aritmetica_completa():

    st.session_state.solucion_completa = True

    st.session_state.ejercicio_finalizado = True


# ==========================================
# INTERFAZ PRINCIPAL DE ARITMÉTICA
# ==========================================

def mostrar_aritmetica(ejercicio):

    resultado = ejercicio["resultado"]

    pasos = resultado["pasos"]

    modalidad = (
        st.session_state.modalidad_ejercicio
    )

    mostrar_identificacion(resultado)

    # Caso donde no existen operaciones

    if not pasos:

        st.info(
            "La expresión no requiere "
            "operaciones adicionales."
        )

        mostrar_resultado_aritmetico(resultado)

        return

    # --------------------------------------
    # SOLUCIÓN DIRECTA COMPLETA
    # --------------------------------------

    if (
        modalidad == "Solución directa"
        and not st.session_state.ejercicio_finalizado
    ):

        st.button(
            "Ver solución directa completa",
            key=(
                f"arit_completa_"
                f"{st.session_state.id_ejercicio}"
            ),
            on_click=activar_aritmetica_completa,
            use_container_width=True
        )

    if st.session_state.solucion_completa:

        mostrar_aritmetica_completa(resultado)

        return

    # --------------------------------------
    # PASOS COMPLETADOS
    # --------------------------------------

    cantidad = (
        len(pasos)
        if st.session_state.ejercicio_finalizado
        else st.session_state.paso_actual
    )

    mostrar_pasos_aritmeticos(
        pasos,
        cantidad
    )

    if st.session_state.ejercicio_finalizado:

        st.progress(1.0)

        mostrar_resultado_aritmetico(resultado)

        return

    # --------------------------------------
    # PASO ACTUAL
    # --------------------------------------

    indice = st.session_state.paso_actual

    paso = pasos[indice]

    concepto = obtener_concepto(paso)

    clave = (
        f"{st.session_state.id_ejercicio}_{indice}"
    )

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

    # --------------------------------------
    # CONOCIMIENTOS PREVIOS
    # --------------------------------------

    if st.session_state.conocimiento_previo is None:

        st.markdown(
            "### Verificación de conocimientos previos"
        )

        st.markdown(
            concepto["pregunta"]
        )

        col1, col2 = st.columns(2)

        with col1:

            st.button(
                "Sí, ya lo sé",
                key=f"arit_conoce_{clave}",
                on_click=registrar_conocimiento,
                args=(True,),
                use_container_width=True
            )

        with col2:

            st.button(
                "No, explícame",
                key=f"arit_no_conoce_{clave}",
                on_click=registrar_conocimiento,
                args=(False,),
                use_container_width=True
            )

        return

    # --------------------------------------
    # EXPLICACIÓN CONCEPTUAL
    # --------------------------------------

    if st.session_state.conocimiento_previo is False:

        mostrar_explicacion_aritmetica(paso)

        st.divider()

    # --------------------------------------
    # MODALIDAD DIRECTA
    # --------------------------------------

    if modalidad == "Solución directa":

        mostrar_desarrollo_aritmetico(paso)

    # --------------------------------------
    # MODALIDAD GUIADA
    # --------------------------------------

    else:

        mostrar_pregunta_aritmetica(
            paso,
            clave
        )

    # --------------------------------------
    # EXPLICACIONES ALTERNATIVAS
    # --------------------------------------

    if st.session_state.explicacion_alternativa:

        st.divider()

        mostrar_alternativa_aritmetica(paso)

    # --------------------------------------
    # VERIFICACIÓN DE COMPRENSIÓN
    # --------------------------------------

    st.divider()

    st.markdown(
        "### Verificación de comprensión"
    )

    st.markdown(
        "**¿Comprendiste esta operación?**"
    )

    puede_avanzar = (
        modalidad == "Solución directa"
        or st.session_state.respuesta_validada
    )

    col1, col2 = st.columns(2)

    with col1:

        st.button(
            "Sí, continuar",
            key=f"arit_continuar_{clave}",
            type="primary",
            disabled=not puede_avanzar,
            on_click=avanzar_paso,
            args=(len(pasos),),
            use_container_width=True
        )

    with col2:

        st.button(
            "No, necesito otra explicación",
            key=f"arit_alternativa_{clave}",
            on_click=solicitar_otra_explicacion,
            use_container_width=True
        )