import math
import uuid
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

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
    graficar_biseccion,
    graficar_biseccion_interactiva,
    graficar_funcion,
)
from database import almacen
from database.conversaciones import (
    cargar_conversacion,
    crear_conversacion,
    guardar_mensaje,
    guardar_resolucion,
    listar_conversaciones,
    ultima_conversacion,
)


# ==========================================
# ESTADO DE LA CONVERSACIÓN
# ==========================================

def inicializar_chat():

    preferencias = almacen.obtener_preferencias()
    modalidad_predeterminada = preferencias.get("modalidad", "Solución guiada")
    if modalidad_predeterminada not in ("Respuesta inmediata", "Solución directa", "Solución guiada"):
        modalidad_predeterminada = "Solución guiada"

    if "conversacion_id" not in st.session_state:
        conversacion_id=ultima_conversacion() or uuid.uuid4().hex
        crear_conversacion(conversacion_id)
        mensajes_guardados,ejercicios_guardados=cargar_conversacion(conversacion_id)
        st.session_state.conversacion_id=conversacion_id
        st.session_state.mensajes=[{"role":m["rol"],"content":m["contenido"],"exercise_id":m["ejercicio_id"]} for m in mensajes_guardados]
        st.session_state.ejercicios_chat={}
        for exercise_id,exercise in ejercicios_guardados.items():
            resultado=exercise["resultado"]
            resultado["chat_id"]=exercise_id
            resultado["_progreso"]=exercise["progreso"]
            st.session_state.ejercicios_chat[exercise_id]=resultado
        if ejercicios_guardados:
            latest=next(reversed(ejercicios_guardados.values()))
            st.session_state.ejercicio_actual=latest["resultado"]
            st.session_state.ejercicio_actual["chat_id"]=latest["id"]
            st.session_state.modalidad=latest["modalidad"]
            st.session_state.problema_contextual=latest["resultado"].get("problema")
            st.session_state._progreso_restaurado=latest["progreso"]

    valores = {
        "mensajes": [],
        "ejercicios_chat": {},
        "modalidad": modalidad_predeterminada,
        "motor": "Automático",
        "ejercicio_actual": None,
        "problema_contextual": None,
        "modalidad_ejercicio": None,
        "pasos": [],
        "id_ejercicio": 0,
        "solucion_completa": False
    }

    for clave, valor in valores.items():

        if clave not in st.session_state:

            st.session_state[clave] = valor

    if st.session_state.ejercicio_actual and not st.session_state.pasos:
        ejercicio=st.session_state.ejercicio_actual
        st.session_state.modalidad_ejercicio=st.session_state.get("modalidad_ejercicio") or st.session_state.modalidad
        if ejercicio.get("metodo")=="biseccion":
            try: st.session_state.pasos=construir_pasos_biseccion(ejercicio["datos"],ejercicio["resultado"])
            except (KeyError,TypeError,ValueError): pass

    inicializar_comprension()
    progreso=st.session_state.pop("_progreso_restaurado",None)
    if progreso:
        st.session_state.paso_actual=max(0,min(int(progreso.get("paso_actual",0)),max(0,len(st.session_state.pasos)-1)))
        st.session_state.solucion_completa=bool(progreso.get("solucion_completa",False))
        st.session_state.ejercicio_finalizado=bool(progreso.get("completado",False))
        st.session_state.respuesta_validada=bool(progreso.get("respuesta_validada",False))
        st.session_state.conocimiento_previo=progreso.get("conocimiento_previo")
        st.session_state.explicacion_alternativa=bool(progreso.get("explicacion_alternativa",False))
        st.session_state.retroalimentacion=progreso.get("retroalimentacion")
        respuesta=progreso.get("respuesta_actual")
        if respuesta is not None:
            st.session_state[f"respuesta_{st.session_state.id_ejercicio}_{st.session_state.paso_actual}"]=respuesta


# ==========================================
# NUEVA CONVERSACIÓN
# ==========================================

def nueva_conversacion():

    inicializar_chat()
    _guardar_estado_ejercicio_actual()

    st.session_state.mensajes = []

    st.session_state.ejercicios_chat = {}
    st.session_state.conversacion_id=uuid.uuid4().hex
    st.session_state.selector_conversacion=st.session_state.conversacion_id
    crear_conversacion(st.session_state.conversacion_id)

    st.session_state.ejercicio_actual = None

    st.session_state.problema_contextual = None

    st.session_state.modalidad_ejercicio = None

    st.session_state.pasos = []

    st.session_state.solucion_completa = False

    st.session_state.id_ejercicio += 1

    reiniciar_comprension()


def cambiar_conversacion():
    conversacion_id=st.session_state.get("selector_conversacion")
    if not conversacion_id or conversacion_id==st.session_state.get("conversacion_id"):
        return
    _guardar_estado_ejercicio_actual()
    crear_conversacion(conversacion_id)
    mensajes,ejercicios=cargar_conversacion(conversacion_id)
    st.session_state.conversacion_id=conversacion_id
    st.session_state.mensajes=[{"role":m["rol"],"content":m["contenido"],"exercise_id":m["ejercicio_id"]} for m in mensajes]
    st.session_state.ejercicios_chat={}
    for exercise_id,entry in ejercicios.items():
        result=entry["resultado"]
        result["chat_id"]=exercise_id
        result["_progreso"]=entry["progreso"]
        st.session_state.ejercicios_chat[exercise_id]=result
    latest=next(reversed(ejercicios.values()),None) if ejercicios else None
    st.session_state.ejercicio_actual=latest["resultado"] if latest else None
    if latest:
        st.session_state.ejercicio_actual["chat_id"]=latest["id"]
        st.session_state.modalidad_ejercicio=latest["modalidad"]
        st.session_state.problema_contextual=latest["resultado"].get("problema")
        st.session_state.modalidad=latest["modalidad"]
        try: st.session_state.pasos=construir_pasos_biseccion(latest["resultado"]["datos"],latest["resultado"]["resultado"])
        except (KeyError,TypeError,ValueError): st.session_state.pasos=[]
    else:
        st.session_state.modalidad_ejercicio=None
        st.session_state.problema_contextual=None
        st.session_state.pasos=[]
    st.session_state.id_ejercicio+=1
    reiniciar_comprension()
    st.session_state._progreso_restaurado=latest["progreso"] if latest else None


def _agregar_mensaje(mensaje):
    st.session_state.mensajes.append(mensaje)
    guardar_mensaje(st.session_state.conversacion_id,mensaje["role"],mensaje["content"],mensaje.get("exercise_id"))


# ==========================================
# MOSTRAR SOLUCIÓN COMPLETA
# ==========================================

def activar_solucion_completa():

    st.session_state.solucion_completa = True

    st.session_state.ejercicio_finalizado = True
    _guardar_estado_ejercicio_actual()


def _registrar_conocimiento_y_guardar(conoce):
    registrar_conocimiento(conoce)
    _guardar_estado_ejercicio_actual()


def _solicitar_explicacion_y_guardar():
    solicitar_otra_explicacion()
    _guardar_estado_ejercicio_actual()


def _avanzar_paso_y_guardar(total_pasos):
    avanzar_paso(total_pasos)
    _guardar_estado_ejercicio_actual()


def _cambiar_a_directa():
    ejercicio=st.session_state.get("ejercicio_actual") or {}
    if st.session_state.get("modalidad_ejercicio")=="Solución guiada":
        ejercicio["_progreso_guiado"]=ejercicio.get("_progreso",{})
    st.session_state.modalidad_ejercicio="Solución directa"
    ejercicio["resultado_revelado"]=True
    st.session_state.solucion_completa=True
    st.session_state.ejercicio_finalizado=True
    _guardar_estado_ejercicio_actual()


def _cambiar_a_guiada():
    ejercicio=st.session_state.get("ejercicio_actual") or {}
    progreso=ejercicio.get("_progreso_guiado")
    if progreso is None and st.session_state.get("modalidad_ejercicio")=="Solución guiada":
        progreso=ejercicio.get("_progreso",{})
    st.session_state.modalidad_ejercicio="Solución guiada"
    st.session_state.solucion_completa=False
    reiniciar_comprension()
    if progreso:
        st.session_state.paso_actual=max(0,min(int(progreso.get("paso_actual",0)),max(0,len(st.session_state.pasos)-1)))
        st.session_state.ejercicio_finalizado=bool(progreso.get("completado",False))
        st.session_state.respuesta_validada=bool(progreso.get("respuesta_validada",False))
        st.session_state.conocimiento_previo=progreso.get("conocimiento_previo")
        st.session_state.explicacion_alternativa=bool(progreso.get("explicacion_alternativa",False))
        st.session_state.retroalimentacion=progreso.get("retroalimentacion")
        respuesta=progreso.get("respuesta_actual")
        if respuesta is not None:
            st.session_state[f"respuesta_{st.session_state.id_ejercicio}_{st.session_state.paso_actual}"]=respuesta
    _guardar_estado_ejercicio_actual()


def _cambiar_a_inmediata():
    ejercicio=st.session_state.get("ejercicio_actual") or {}
    if st.session_state.get("modalidad_ejercicio")=="Solución guiada":
        ejercicio["_progreso_guiado"]=ejercicio.get("_progreso",{})
    st.session_state.modalidad_ejercicio="Respuesta inmediata"
    ejercicio["resultado_revelado"]=True
    st.session_state.solucion_completa=False
    _guardar_estado_ejercicio_actual()


def _guardar_estado_ejercicio_actual():
    ejercicio=st.session_state.get("ejercicio_actual")
    if not ejercicio or not ejercicio.get("chat_id"): return
    progreso={"paso_actual":st.session_state.get("paso_actual",0),
         "solucion_completa":st.session_state.get("solucion_completa",False),
         "completado":st.session_state.get("ejercicio_finalizado",False),
         "respuesta_validada":st.session_state.get("respuesta_validada",False),
         "conocimiento_previo":st.session_state.get("conocimiento_previo"),
         "explicacion_alternativa":st.session_state.get("explicacion_alternativa",False),
         "retroalimentacion":st.session_state.get("retroalimentacion"),
         "respuesta_actual":st.session_state.get(f"respuesta_{st.session_state.get('id_ejercicio',0)}_{st.session_state.get('paso_actual',0)}"),
         "modalidad":st.session_state.modalidad_ejercicio,
         "resultado_revelado":ejercicio.get("resultado_revelado",False)}
    ejercicio["_progreso"]=progreso
    guardar_resolucion(st.session_state.conversacion_id,ejercicio["chat_id"],
        (ejercicio.get("problema") or {}).get("consulta_original","Ejercicio guardado"),
        st.session_state.modalidad_ejercicio,ejercicio,progreso)


def _retomar_ejercicio(ejercicio_id,modalidad):
    ejercicio=st.session_state.ejercicios_chat.get(ejercicio_id)
    if not ejercicio: return
    st.session_state.ejercicio_actual=ejercicio
    st.session_state.modalidad_ejercicio=modalidad
    st.session_state.problema_contextual=ejercicio.get("problema") or (ejercicio.get("datos") or {}).get("problema")
    st.session_state.id_ejercicio+=1
    st.session_state.solucion_completa=modalidad=="Solución directa"
    if modalidad in ("Respuesta inmediata","Solución directa"):
        ejercicio["resultado_revelado"]=True
    if ejercicio.get("metodo")=="biseccion":
        st.session_state.pasos=construir_pasos_biseccion(ejercicio["datos"],ejercicio["resultado"])
    reiniciar_comprension()
    progreso=(ejercicio.get("_progreso_guiado") or (ejercicio.get("_progreso",{}) if ejercicio.get("_progreso",{}).get("modalidad")=="Solución guiada" else {})) if modalidad=="Solución guiada" else {}
    st.session_state.paso_actual=max(0,min(int(progreso.get("paso_actual",0)),max(0,len(st.session_state.pasos)-1)))
    st.session_state.ejercicio_finalizado=bool(progreso.get("completado",False))
    st.session_state.respuesta_validada=bool(progreso.get("respuesta_validada",False))
    st.session_state.conocimiento_previo=progreso.get("conocimiento_previo")
    st.session_state.explicacion_alternativa=bool(progreso.get("explicacion_alternativa",False))
    st.session_state.retroalimentacion=progreso.get("retroalimentacion")
    if progreso.get("respuesta_actual") is not None:
        st.session_state[f"respuesta_{st.session_state.id_ejercicio}_{st.session_state.paso_actual}"]=progreso["respuesta_actual"]
    st.session_state._progreso_restaurado=None
    progreso["modalidad"]=modalidad
    ejercicio["_progreso"]=progreso
    guardar_resolucion(st.session_state.conversacion_id,ejercicio_id,(ejercicio.get("problema") or {}).get("consulta_original",""),modalidad,ejercicio,progreso)


# ==========================================
# PROCESAMIENTO DE CONSULTAS
# ==========================================

def procesar_consulta(consulta):

    inicializar_chat()
    contexto_previo=st.session_state.get("problema_contextual")
    _guardar_estado_ejercicio_actual()

    _agregar_mensaje({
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

        _agregar_mensaje({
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

    resultado = resolver_local(consulta,contexto_previo)
    almacen.guardar_ejercicio(
        consulta,
        resultado.get("metodo") or "consulta local",
        resultado,
        exitoso=resultado.get("exito", False)
    )

    if not resultado["exito"]:
        if resultado.get("problema"):
            st.session_state.problema_contextual=resultado["problema"]

        _agregar_mensaje({
            "role": "assistant",
            "content": (
                "### Interpretación del ejercicio\n\n"
                + resultado["mensaje"]
            )
        })

        return

    if resultado.get("metodo") == "seguimiento_contextual":
        st.session_state.problema_contextual=resultado.get("problema",contexto_previo)
        _agregar_mensaje({"role":"assistant","content":resultado["mensaje"]})
        return

    if resultado.get("problema"):
        st.session_state.problema_contextual=resultado["problema"]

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

        _agregar_mensaje({
            "role": "assistant",
            "content": (
                "### Error al construir la solución\n\n"
                f"No fue posible generar el procedimiento: "
                f"{error}"
            )
        })

        return

    st.session_state.ejercicio_actual = resultado
    ejercicio_id=uuid.uuid4().hex
    resultado["chat_id"]=ejercicio_id
    resultado["resultado_revelado"]=st.session_state.modalidad in ("Respuesta inmediata","Solución directa")
    st.session_state.ejercicios_chat[ejercicio_id]=resultado

    st.session_state.modalidad_ejercicio = (
        st.session_state.modalidad
    )

    st.session_state.pasos = pasos
    progreso_inicial={
        "paso_actual":0,"solucion_completa":False,"completado":False,
        "modalidad":st.session_state.modalidad,
        "resultado_revelado":resultado["resultado_revelado"]
    }
    resultado["_progreso"]=progreso_inicial
    guardar_resolucion(st.session_state.conversacion_id,ejercicio_id,consulta,st.session_state.modalidad,resultado,progreso_inicial)

    _agregar_mensaje({
        "role": "assistant",
        "exercise_id": ejercicio_id,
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

            exercise_id=mensaje.get("exercise_id")
            active=st.session_state.get("ejercicio_actual") or {}
            if exercise_id and exercise_id!=active.get("chat_id"):
                previous=st.session_state.get("ejercicios_chat",{}).get(exercise_id)
                if previous:
                    progreso=previous.get("_progreso", {})
                    resultado_revelado=(
                        previous.get("resultado_revelado", False)
                        or progreso.get("resultado_revelado", False)
                        or progreso.get("completado", False)
                    )
                    if resultado_revelado and previous.get("metodo")=="aritmetica":
                        valor=previous["resultado"].get("resultado_decimal",previous["resultado"].get("resultado_exacto"))
                        st.success(f"Resultado: {valor}")
                    elif resultado_revelado and previous.get("metodo")=="biseccion":
                        variable=(previous.get("problema") or previous.get("datos",{}).get("problema") or {}).get("incognita","x")
                        st.success(f"Resultado guardado: {variable} ≈ {previous['resultado'].get('raiz')}")
                    with st.expander("Ver resultado y datos de este ejercicio"):
                        if not resultado_revelado:
                            st.info("Este ejercicio guiado sigue pendiente. Retómalo para continuar; la respuesta aún no se ha revelado.")
                        elif previous.get("metodo")=="biseccion":
                            mostrar_resultado_inmediato(previous)
                        elif resultado_revelado and previous.get("metodo")=="aritmetica":
                            valor=previous["resultado"].get("resultado_decimal",previous["resultado"].get("resultado_exacto"))
                            st.success(f"Resultado: {valor}")
                        c1,c2=st.columns(2)
                        c1.button("Retomar guiado",key=f"resume_guide_{exercise_id}",on_click=_retomar_ejercicio,args=(exercise_id,"Solución guiada"))
                        c2.button("Ver procedimiento",key=f"resume_direct_{exercise_id}",on_click=_retomar_ejercicio,args=(exercise_id,"Solución directa"))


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

            _guardar_estado_ejercicio_actual()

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

    if modalidad=="Solución directa" and ejercicio.get("chat_id"):
        st.button("Resolver este ejercicio de forma guiada",key=f"guided_{ejercicio['chat_id']}",on_click=_cambiar_a_guiada)
    elif modalidad=="Solución guiada" and ejercicio.get("chat_id"):
        st.button("Ver respuesta inmediata",key=f"immediate_{ejercicio['chat_id']}",on_click=_cambiar_a_inmediata)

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
                on_click=_registrar_conocimiento_y_guardar,
                args=(True,),
                use_container_width=True
            )

        with col2:

            st.button(
                "No, explícame",
                key=f"no_conoce_{clave}",
                on_click=_registrar_conocimiento_y_guardar,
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
            on_click=_avanzar_paso_y_guardar,
            args=(len(pasos),),
            use_container_width=True
        )

    with col2:

        st.button(
            "No, necesito otra explicación",
            key=f"otra_explicacion_{clave}",
            on_click=_solicitar_explicacion_y_guardar,
            use_container_width=True
        )

def mostrar_resultado_inmediato(ejercicio,controles=False):
    """Resumen orientado al resultado, sin pasos pedagógicos bloqueantes."""
    datos=ejercicio["datos"]
    resultado=ejercicio["resultado"]
    problema=ejercicio.get("problema") or datos.get("problema") or {}
    variable=problema.get("incognita","x")
    unidad=resultado.get("unidad_raiz")
    st.subheader("Resultado")
    valor=f"{resultado['raiz']:.10g}"
    st.success(f"{variable} ≈ {valor} {unidad or ''}".strip())
    c1,c2,c3=st.columns(3)
    c1.metric("Método", "Bisección")
    c2.metric("Iteraciones",resultado["iteraciones"])
    c3.metric("Convergencia","Sí" if resultado["convergencia"] else "No")
    if resultado.get("cota_error") is not None:
        st.caption(f"Cota de error final: {resultado['cota_error']:.6g}; tolerancia: {resultado['tolerancia']:.6g}.")
    if ejercicio.get("modelo_contextual"):
        st.markdown("### Interpretación del problema")
        st.write(f"**Enunciado:** {problema.get('consulta_original','')}")
        st.write(f"**Modelo:** {problema.get('ecuacion_original','')}")
        st.write(f"**Función residual:** {problema.get('funcion_residual','')}")
        if problema.get("datos"):
            df=pd.DataFrame([{"Dato":d["nombre"],"Símbolo":d["simbolo"],"Valor":d["valor"],"Unidad":d.get("unidad"),"Origen":d["procedencia"]} for d in problema["datos"].values()])
            st.dataframe(df,hide_index=True,use_container_width=True)
        if problema.get("supuestos"):
            with st.expander("Supuestos y valores predeterminados"):
                for supuesto in problema["supuestos"]: st.write(f"- {supuesto}")
        if problema.get("explicacion_intervalo"):
            with st.expander("Cómo se eligió el intervalo"):
                st.write(problema["explicacion_intervalo"])
        verif=resultado.get("verificacion_modelo")
        if verif:
            with st.expander("Verificación al sustituir la raíz"):
                if "velocidad_predicha_m_s" in verif:
                    st.write(f"Velocidad calculada: {verif['velocidad_predicha_m_s']:.10g} m/s.")
                    st.write(f"Velocidad observada: {verif['velocidad_objetivo_m_s']:.10g} m/s.")
                    st.write(f"Residuo de velocidad: {verif['residuo_m_s']:.4g} m/s.")
                    st.caption(verif.get("nota","Comprobación numérica, no demostración analítica."))
                else:
                    st.write(f"Residuo de la ecuación en la aproximación: {verif.get('residuo_en_raiz',float('nan')):.4g}.")
                    st.caption("Es una comprobación numérica del residuo.")
    if resultado.get("tabla"):
        with st.expander("Tabla de iteraciones"):
            tabla=pd.DataFrame(resultado["tabla"])
            st.dataframe(tabla,use_container_width=True)
            result_id=ejercicio.get("chat_id",st.session_state.id_ejercicio)
            st.download_button("Descargar iteraciones CSV",tabla.to_csv(index=False).encode("utf-8-sig"),"numlab_iteraciones.csv","text/csv",key=f"csv_inmediato_{result_id}")
    if problema.get("solicitudes") or ejercicio.get("modelo_contextual"):
        try:
            a,b=resultado["a_inicial"],resultado["b_inicial"]
            if resultado.get("tabla"):
                fig=graficar_biseccion_interactiva(datos["funcion"],resultado)
            else:
                fig=graficar_funcion(datos["funcion"],a,b,raiz=resultado["raiz"],titulo="Función residual y raíz aproximada")
            if variable!="x":
                fig.update_xaxes(title_text=f"{variable} ({unidad})" if unidad else variable)
                fig.update_yaxes(title_text="Residuo")
            st.markdown("### Gráfica de la función residual")
            st.plotly_chart(fig,use_container_width=True)
        except Exception as exc:
            st.info(f"No se pudo generar la gráfica del residual: {exc}")
    if problema.get("modelo")=="modelo.caida_resistencia_lineal":
        try:
            p=problema["datos"]
            g,m,c=(p[k]["valor"] for k in ("g","m","c"))
            objetivo=p["v"]["valor"]
            tmax=p["t"]["valor"]
            tt=np.linspace(0,tmax*1.5,300)
            vv=(g*m/c)*(-np.expm1(-c*tt/m))
            fig=go.Figure()
            fig.add_trace(go.Scatter(x=tt,y=vv,mode="lines",name="v(t)"))
            fig.add_trace(go.Scatter(x=[tmax],y=[objetivo],mode="markers",name="Dato observado",marker={"size":11}))
            fig.update_layout(title="Velocidad del paracaidista según el modelo",xaxis_title="Tiempo (s)",yaxis_title="Velocidad (m/s)")
            st.plotly_chart(fig,use_container_width=True)
        except (KeyError,TypeError,ValueError,ZeroDivisionError):
            pass
    st.caption("NumLab resolvió el problema con algoritmos locales. La verificación mostrada es numérica.")
    if controles:
        col1,col2=st.columns(2)
        col1.button("Ver procedimiento completo",key=f"direct_{ejercicio.get('chat_id',st.session_state.id_ejercicio)}",on_click=_cambiar_a_directa,use_container_width=True)
        col2.button("Resolver de forma guiada",key=f"guided_{ejercicio.get('chat_id',st.session_state.id_ejercicio)}",on_click=_cambiar_a_guiada,use_container_width=True)


def mostrar_resultado_modelado(ejercicio,inmediato=False):
    mostrar_resultado_inmediato(ejercicio)
    if not inmediato:
        with st.expander("Procedimiento matemático completo",expanded=True):
            st.markdown("1. Se iguala la predicción del modelo al valor observado.")
            st.latex(r"v(t)=\frac{gm}{c}\left(1-e^{-ct/m}\right)")
            problema=ejercicio.get("problema") or ejercicio["datos"].get("problema",{})
            st.write("2. Se sustituyen los parámetros conocidos y se resta la observación para formar el residuo.")
            st.write(problema.get("funcion_residual",""))
            st.write("3. Se verifica el cambio de signo y se aplica bisección; cada iteración reduce a la mitad la longitud del intervalo.")
            st.latex(r"p_n=\frac{a_n+b_n}{2},\qquad E_n\leq\frac{b_n-a_n}{2}")
            st.write("4. Se sustituye la aproximación obtenida en el modelo y se compara con la observación.")
        st.button("Continuar con tutoría guiada",key=f"guided_{ejercicio.get('chat_id',st.session_state.id_ejercicio)}",on_click=_cambiar_a_guiada)


def mostrar_resultado_ecuacion(ejercicio,directa=False):
    mostrar_resultado_inmediato(ejercicio)
    if directa:
        problema=ejercicio.get("problema") or ejercicio["datos"].get("problema",{})
        with st.expander("Construcción de la ecuación y procedimiento",expanded=True):
            st.write("Ecuaciones reconocidas:",problema.get("ecuacion_original",""))
            st.write("Residual resuelto:",problema.get("funcion_residual",""))
            st.write("Intervalo inicial:",problema.get("intervalo"))
            st.write(problema.get("explicacion_intervalo",""))
            st.markdown("Bisección conserva el subintervalo con cambio de signo y reduce su longitud a la mitad en cada iteración.")
            st.latex(r"p_n=\frac{a_n+b_n}{2},\qquad E_n\leq\frac{b_n-a_n}{2}")
        st.button("Continuar con tutoría guiada",key=f"guided_{ejercicio.get('chat_id',st.session_state.id_ejercicio)}",on_click=_cambiar_a_guiada)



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

    conversaciones=listar_conversaciones()
    if conversaciones:
        opciones={item["id"]:item["titulo"] for item in conversaciones}
        if st.session_state.conversacion_id not in opciones:
            opciones[st.session_state.conversacion_id]="Conversación actual"
        actual=st.session_state.conversacion_id
        st.selectbox("Conversación",options=list(opciones),format_func=lambda key:opciones.get(key,key),
            index=list(opciones).index(actual),key="selector_conversacion",on_change=cambiar_conversacion)

    # --------------------------------------
    # CONFIGURACIÓN DE LA MODALIDAD
    # --------------------------------------

    col1, col2 = st.columns([4, 1])

    with col1:

        st.radio(
            "Modalidad de resolución:",
            [
                "Respuesta inmediata",
                "Solución directa",
                "Solución guiada"
            ],
            horizontal=True,
            key="modalidad",
            on_change=lambda: almacen.guardar_preferencia("modalidad", st.session_state.modalidad)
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

                Una herramienta local para aprender matemáticas,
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
                inmediato = st.session_state.modalidad_ejercicio == "Respuesta inmediata"
                physical_model=(ejercicio.get("problema") or {}).get("modelo")=="modelo.caida_resistencia_lineal"
                if inmediato:
                    mostrar_resultado_inmediato(ejercicio,controles=True)
                elif physical_model and st.session_state.modalidad_ejercicio == "Solución directa":
                    mostrar_resultado_modelado(ejercicio)
                elif physical_model:
                    if ejercicio.get("resultado_revelado"):
                        st.info("La respuesta de este ejercicio ya fue revelada anteriormente. Puedes estudiar el procedimiento guiado sin perder el resultado previo.")
                        with st.expander("Mostrar resultado ya revelado"):
                            st.write(ejercicio["resultado"].get("raiz"))
                    st.info("Interpreté el modelo de resistencia lineal y extraje los datos del enunciado. El procedimiento se mostrará paso a paso; la respuesta final aparece al terminar.")
                    mostrar_procedimiento(ejercicio)
                elif st.session_state.modalidad_ejercicio=="Solución directa":
                    mostrar_resultado_ecuacion(ejercicio,directa=True)
                else:
                    if st.session_state.modalidad_ejercicio=="Solución guiada" and ejercicio.get("resultado_revelado"):
                        st.info("Esta respuesta ya fue revelada. El resultado permanece guardado mientras recorres la tutoría.")
                        with st.expander("Mostrar resultado ya revelado"):
                            st.write(ejercicio["resultado"].get("raiz"))
                    mostrar_procedimiento(ejercicio)

            elif ejercicio["metodo"] == "aritmetica":
                if st.session_state.modalidad_ejercicio == "Respuesta inmediata":
                    valor=ejercicio["resultado"].get("resultado_decimal",ejercicio["resultado"].get("resultado_exacto"))
                    st.success(f"Resultado: {valor}")
                    st.caption("Calculado localmente. Cambia a solución directa o guiada para ver los pasos.")
                else:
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
