import ast
import sympy as sp


# Variable matemática principal
x = sp.Symbol("x", real=True)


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

                return FUNCIONES[nombre](argumento)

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

        return interpretar_nodo(arbol.body)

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


def obtener_latex(expresion):

    expresion_simbolica = interpretar_expresion(expresion)

    return sp.latex(expresion_simbolica)