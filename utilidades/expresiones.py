import ast
import sympy as sp


# Variable matemática principal
x = sp.Symbol("x", real=True)
_UNIDAD_ANGULAR = "Radianes"


def configurar_unidad_angular(unidad):
    global _UNIDAD_ANGULAR
    if unidad not in ("Radianes", "Grados"):
        raise ValueError("Unidad angular no admitida.")
    _UNIDAD_ANGULAR = unidad


def obtener_unidad_angular():
    return _UNIDAD_ANGULAR


# Funciones matemáticas permitidas
FUNCIONES = {
    "sin": sp.sin,
    "sen": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sqrt": sp.sqrt,
    "exp": sp.exp,
    "ln": sp.log,
    "log": sp.log,
    "abs": sp.Abs,
    "sinh": sp.sinh,
    "cosh": sp.cosh
}


# Constantes y variables permitidas
SIMBOLOS = {
    "x": x,
    "pi": sp.pi,
    "e": sp.E,
    "E": sp.E
}


def normalizar_expresion(expresion):

    expresion = expresion.strip()

    expresion = expresion.replace("^", "**")
    expresion = expresion.replace("²", "**2")
    expresion = expresion.replace("³", "**3")
    expresion = expresion.replace("−", "-")
    expresion = expresion.replace("×", "*")
    expresion = expresion.replace("÷", "/")
    expresion = expresion.replace("π", "pi")
    expresion = expresion.replace("√", "sqrt")

    return expresion


def interpretar_nodo(nodo):

    # Valores numéricos
    if isinstance(nodo, ast.Constant):

        if type(nodo.value) is int:
            return sp.Integer(nodo.value)

        if type(nodo.value) is float:
            return sp.Float(nodo.value)

    # Variables y constantes
    if isinstance(nodo, ast.Name):

        if nodo.id in SIMBOLOS:
            return SIMBOLOS[nodo.id]

    # Operaciones matemáticas
    if isinstance(nodo, ast.BinOp):

        izquierda = interpretar_nodo(nodo.left)
        derecha = interpretar_nodo(nodo.right)

        if isinstance(nodo.op, ast.Add):
            return izquierda + derecha

        if isinstance(nodo.op, ast.Sub):
            return izquierda - derecha

        if isinstance(nodo.op, ast.Mult):
            return izquierda * derecha

        if isinstance(nodo.op, ast.Div):
            return izquierda / derecha

        if isinstance(nodo.op, ast.Pow):
            if derecha.is_number and abs(float(derecha)) > 10000:
                raise ValueError("El exponente excede el límite de cálculo local.")
            return izquierda ** derecha

    # Signos positivos y negativos
    if isinstance(nodo, ast.UnaryOp):

        valor = interpretar_nodo(nodo.operand)

        if isinstance(nodo.op, ast.USub):
            return -valor

        if isinstance(nodo.op, ast.UAdd):
            return valor

    # Funciones matemáticas
    if isinstance(nodo, ast.Call):

        if isinstance(nodo.func, ast.Name):

            nombre = nodo.func.id

            if nombre in FUNCIONES:

                if len(nodo.args) != 1 or nodo.keywords:
                    raise ValueError(
                        "La función debe recibir un argumento."
                    )

                argumento = interpretar_nodo(nodo.args[0])
                if _UNIDAD_ANGULAR == "Grados" and nombre in ("sin", "sen", "cos", "tan"):
                    argumento = argumento * sp.pi / 180
                valor = FUNCIONES[nombre](argumento)
                if _UNIDAD_ANGULAR == "Grados" and nombre in ("asin", "acos", "atan"):
                    valor = valor * 180 / sp.pi
                return valor

    raise ValueError(
        "La expresión contiene elementos no permitidos."
    )


def interpretar_expresion(expresion):

    expresion = normalizar_expresion(expresion)

    if not expresion:
        raise ValueError("La expresión está vacía.")

    if len(expresion) > 300:
        raise ValueError("La expresión es demasiado extensa.")

    try:

        arbol = ast.parse(expresion, mode="eval")

        if sum(1 for _ in ast.walk(arbol)) > 200:
            raise ValueError("La expresión tiene demasiadas operaciones.")

        return interpretar_nodo(arbol.body)

    except ValueError:
        raise

    except Exception as error:

        raise ValueError(
            f"Expresión matemática inválida: {expresion}"
        ) from error


def crear_funcion(expresion):

    expresion_simbolica = interpretar_expresion(expresion)

    funcion = sp.lambdify(
        x,
        expresion_simbolica,
        modules=["numpy"]
    )

    return expresion_simbolica, funcion


def validar_continuidad_intervalo(expresion_simbolica, a, b):
    """Require a symbolic continuity check before using a bracketing method."""
    intervalo = sp.Interval(float(a), float(b))
    try:
        dominio = sp.calculus.util.continuous_domain(
            expresion_simbolica, x, intervalo
        )
        puntos_excluidos = intervalo - dominio
    except (NotImplementedError, TypeError, ValueError) as exc:
        raise ValueError(
            "No pude comprobar la continuidad de la función en todo el "
            "intervalo. Bisección requiere un intervalo donde pueda "
            "justificarse esa condición."
        ) from exc

    if puntos_excluidos != sp.EmptySet:
        raise ValueError(
            "La función no es continua en todo el intervalo "
            f"[{float(a):g}, {float(b):g}] (hay puntos fuera de su dominio). "
            "El cambio de signo no basta para garantizar una raíz; elige "
            "un intervalo continuo."
        )
    return True


def obtener_latex(expresion):

    expresion_simbolica = interpretar_expresion(expresion)

    return sp.latex(expresion_simbolica)
