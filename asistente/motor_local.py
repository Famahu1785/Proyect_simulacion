from asistente.interpretador import interpretar_consulta

from metodos.biseccion import biseccion

from matematicas.aritmetica import resolver_aritmetica


# ==========================================
# MÉTODOS MATEMÁTICOS DISPONIBLES
# ==========================================

METODOS_DISPONIBLES = {
    "biseccion": biseccion,
    "aritmetica": resolver_aritmetica
}


# ==========================================
# MOTOR MATEMÁTICO LOCAL
# ==========================================

def resolver_local(consulta):

    try:

        # Interpretar la consulta del estudiante

        datos = interpretar_consulta(
            consulta
        )

        metodo = datos["metodo"]

        # Verificar si se reconoció un método

        if metodo is None:

            return {
                "exito": False,

                "mensaje": (
                    "No pude identificar una operación "
                    "o método matemático compatible "
                    "con el motor local.\n\n"

                    "Actualmente puedo resolver:\n\n"

                    "- Operaciones aritméticas.\n"
                    "- Fracciones.\n"
                    "- Potencias y raíces.\n"
                    "- Funciones trigonométricas básicas.\n"
                    "- Logaritmos naturales.\n"
                    "- Método de bisección."
                )
            }

        # Verificar disponibilidad del método

        if metodo not in METODOS_DISPONIBLES:

            return {
                "exito": False,

                "mensaje": (
                    f"Identifiqué el método {metodo}, "
                    "pero todavía no está implementado "
                    "en el motor local."
                )
            }

        # Verificar los datos necesarios

        if not datos["completo"]:

            faltantes = "\n".join(
                f"- {dato}"
                for dato in datos["faltantes"]
            )

            return {
                "exito": False,

                "mensaje": (
                    "Necesito los siguientes datos "
                    "para resolver el ejercicio:\n\n"

                    f"{faltantes}\n\n"

                    "Vuelve a enviar el enunciado completo."
                )
            }

        # ==================================
        # OPERACIONES ARITMÉTICAS
        # ==================================

        if metodo == "aritmetica":

            resultado = resolver_aritmetica(
                datos["expresion"]
            )

        # ==================================
        # MÉTODO DE BISECCIÓN
        # ==================================

        elif metodo == "biseccion":

            resultado = biseccion(
                datos["funcion"],
                datos["a"],
                datos["b"],
                datos["tolerancia"]
            )

        # ==================================
        # RESPUESTA DEL MOTOR LOCAL
        # ==================================

        return {
            "exito": True,
            "motor": "Local",
            "metodo": metodo,
            "datos": datos,
            "resultado": resultado
        }

    except Exception as error:

        return {
            "exito": False,

            "mensaje": (
                "No fue posible resolver "
                f"el ejercicio: {error}"
            )
        }