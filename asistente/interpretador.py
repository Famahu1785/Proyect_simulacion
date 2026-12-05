import re
import math
import unicodedata
import ast


from utilidades.expresiones import normalizar_expresion
from utilidades.expresiones import interpretar_expresion


def normalizar_texto(texto):

    texto = texto.lower()

    texto = unicodedata.normalize(
        "NFD",
        texto
    )

    texto = "".join(
        caracter
        for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    texto = texto.replace("−", "-")

    return texto


def convertir_numero(texto):

    expresion = interpretar_expresion(
        texto.strip()
    )

    if expresion.free_symbols:

        raise ValueError(
            "Se esperaba un valor numérico."
        )

    valor = float(expresion)

    if not math.isfinite(valor):

        raise ValueError(
            "El valor debe ser finito."
        )

    return valor


def identificar_metodo(consulta):

    texto = normalizar_texto(consulta)

    if "biseccion" in texto:
        return "biseccion"

    if "newton" in texto and "raphson" in texto:
        return "newton_raphson"

    if "secante" in texto:
        return "secante"

    if "falsa posicion" in texto:
        return "falsa_posicion"

    if "lagrange" in texto:
        return "lagrange"

    if "diferencias divididas" in texto:
        return "diferencias_divididas"

    if "taylor" in texto or "maclaurin" in texto:
        return "taylor"

    if "derivada" in texto or "derivar" in texto:
        return "derivada"

    if "integral" in texto or "integrar" in texto:
        return "integral"

    return None


def extraer_funcion(consulta):

    # Formato f(x) = expresión

    coincidencia = re.search(
        r"f\s*\(\s*x\s*\)\s*=\s*([^=,\n;]+)",
        consulta,
        re.IGNORECASE
    )

    if coincidencia:

        funcion = coincidencia.group(1).strip()

        funcion = re.split(
            r"\s+(?:en|con|para)\s+",
            funcion,
            maxsplit=1,
            flags=re.IGNORECASE
        )[0]

        return funcion.strip()

    # Formato expresión = 0

    coincidencia = re.search(
        r"([0-9xX(][0-9a-zA-Z\s+\-*/^().²³−]*?)"
        r"\s*=\s*0\b",
        consulta
    )

    if coincidencia:

        return coincidencia.group(1).strip()

    return None


def extraer_intervalo(consulta):

    coincidencia = re.search(
        r"\[\s*([^,\]]+)\s*,\s*([^\]]+)\s*\]",
        consulta
    )

    if coincidencia:

        a = convertir_numero(
            coincidencia.group(1)
        )

        b = convertir_numero(
            coincidencia.group(2)
        )

        return a, b

    return None


def extraer_tolerancia(consulta):

    texto = normalizar_texto(consulta)

    patron = (
        r"(?:tolerancia|precision|epsilon|error)"
        r"\s*(?:de|=|:)?\s*"
        r"([0-9]+(?:\.[0-9]+)?"
        r"(?:[eE][+-]?\d+|"
        r"\s*\^\s*(?:\([+-]?\d+\)|[+-]?\d+))?)"
    )

    coincidencia = re.search(
        patron,
        texto
    )

    if coincidencia:

        return convertir_numero(
            coincidencia.group(1)
        )

    return None

# ==========================================
# IDENTIFICAR EXPRESIONES ARITMÉTICAS
# ==========================================

def es_expresion_aritmetica(expresion):

    try:

        expresion = normalizar_expresion(expresion)

        if not expresion or len(expresion) > 300:
            return False

        arbol = ast.parse(
            expresion,
            mode="eval"
        )

        nombres_permitidos = {
            "pi", "e", "E",
            "sqrt", "abs",
            "sin", "sen", "cos", "tan",
            "ln", "log", "exp"
        }

        nodos_permitidos = (
            ast.Expression,
            ast.BinOp,
            ast.UnaryOp,
            ast.Constant,
            ast.Name,
            ast.Load,
            ast.Call,
            ast.Add,
            ast.Sub,
            ast.Mult,
            ast.Div,
            ast.Pow,
            ast.USub,
            ast.UAdd
        )

        for nodo in ast.walk(arbol):

            if not isinstance(nodo, nodos_permitidos):
                return False

            if isinstance(nodo, ast.Name):

                if nodo.id not in nombres_permitidos:
                    return False

            if isinstance(nodo, ast.Constant):

                if type(nodo.value) not in (int, float):
                    return False

        return True

    except (SyntaxError, ValueError):

        return False


# ==========================================
# EXTRAER OPERACIÓN DE UNA CONSULTA
# ==========================================

def extraer_aritmetica(consulta):

    texto = normalizar_texto(consulta).strip()

    texto = texto.strip("¿?¡!")

    prefijos = [
        "cuanto es",
        "cuanto da",
        "cual es el resultado de",
        "resuelve",
        "resolver",
        "calcula",
        "calcular",
        "evalua",
        "evaluar",
        "simplifica",
        "simplificar"
    ]

    for prefijo in prefijos:

        if texto.startswith(prefijo + " "):

            texto = texto[len(prefijo):].strip()

            break

    texto = texto.rstrip(".").strip()

    # Reconocer algunas expresiones escritas en palabras

    texto = re.sub(
        r"^(?:la\s+)?raiz cuadrada de\s+(.+)$",
        r"sqrt(\1)",
        texto
    )

    texto = re.sub(
        r"^(?:el\s+)?valor absoluto de\s+(.+)$",
        r"abs(\1)",
        texto
    )

    if es_expresion_aritmetica(texto):

        return texto

    return None

def interpretar_consulta(consulta):

    metodo = identificar_metodo(consulta)

    # Identificar operaciones matemáticas básicas

    if metodo is None:

        expresion = extraer_aritmetica(consulta)

        if expresion is not None:

            return {
                "metodo": "aritmetica",
                "expresion": expresion,
                "completo": True,
                "faltantes": []
            }

    resultado = {
        "metodo": metodo,
        "funcion": None,
        "a": None,
        "b": None,
        "tolerancia": None,
        "completo": False,
        "faltantes": []
    }

    if metodo == "biseccion":

        resultado["funcion"] = extraer_funcion(
            consulta
        )

        intervalo = extraer_intervalo(
            consulta
        )

        if intervalo:

            resultado["a"] = intervalo[0]
            resultado["b"] = intervalo[1]

        resultado["tolerancia"] = (
            extraer_tolerancia(consulta)
        )

        campos = {
            "funcion": "La función f(x)",
            "a": "El límite inferior del intervalo",
            "b": "El límite superior del intervalo",
            "tolerancia": "La tolerancia"
        }

        for campo, descripcion in campos.items():

            if resultado[campo] is None:

                resultado["faltantes"].append(
                    descripcion
                )

        resultado["completo"] = (
            len(resultado["faltantes"]) == 0
        )

    return resultado