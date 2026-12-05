import math
import sympy as sp

from utilidades.expresiones import interpretar_expresion


def construir_pasos_biseccion(datos, resultado):

    # ==========================================
    # OBTENER LOS DATOS DEL EJERCICIO
    # ==========================================

    expresion = interpretar_expresion(
        datos["funcion"]
    )

    funcion_latex = sp.latex(expresion)

    a = resultado["a_inicial"]
    b = resultado["b_inicial"]

    fa = resultado["fa_inicial"]
    fb = resultado["fb_inicial"]

    tolerancia = resultado["tolerancia"]

    # ==========================================
    # PASO 1. IDENTIFICACIÓN DEL PROBLEMA
    # ==========================================

    pasos = [
        {
            "titulo": "Identificación del problema",

            "titulo_explicacion": (
                "Explicación de las raíces de una función"
            ),

            "titulo_desarrollo": (
                "Planteamiento matemático del problema"
            ),

            "titulo_alternativa": (
                "Ejemplo sencillo de una raíz"
            ),

            "titulo_grafica": (
                "Representación gráfica de la función"
            ),

            "contenido": (
                "Primero debemos identificar los datos "
                "proporcionados en el enunciado y comprender "
                "qué nos solicita el ejercicio.\n\n"

                "El objetivo es encontrar una raíz de la "
                "función utilizando el método de bisección.\n\n"

                "**Datos proporcionados:**\n\n"

                f"- Función: {datos['funcion']}.\n"
                f"- Límite inferior: a = {a:g}.\n"
                f"- Límite superior: b = {b:g}.\n"
                f"- Tolerancia: {tolerancia:.8g}.\n"
                "- Método: Bisección."
            ),

            "formulas": [
                rf"f(x)={funcion_latex}",
                rf"[a,b]=[{a:g},{b:g}]",
                rf"\varepsilon={tolerancia:.8g}",
                r"f(x)=0"
            ],

            "conocimiento": (
                "¿Sabes qué significa encontrar "
                "la raíz de una función?"
            ),

            "explicacion_previa": (
                "Una raíz es un valor de x que hace que "
                "el resultado de evaluar una función "
                "sea exactamente cero.\n\n"

                "Matemáticamente, buscamos un número p "
                "que satisfaga la condición f(p) = 0.\n\n"

                "Gráficamente corresponde a un punto "
                "donde la función intersecta o toca "
                "el eje horizontal.\n\n"

                "El método de bisección permite aproximar "
                "una raíz mediante la reducción sucesiva "
                "de un intervalo."
            ),

            "formulas_previas": [
                r"f(p)=0"
            ],

            "alternativa": (
                "Supongamos que tenemos la función "
                "f(x) = x - 3.\n\n"

                "Si sustituimos x = 3, obtenemos:\n\n"

                "f(3) = 3 - 3 = 0.\n\n"

                "Por lo tanto, 3 es una raíz de la "
                "función.\n\n"

                "Esto es precisamente lo que buscamos "
                "con bisección: un valor que haga que "
                "la función sea igual o muy cercana a cero."
            ),

            "pregunta_guiada": (
                "¿Qué condición debe satisfacer "
                "una raíz de la función?"
            ),

            "pista": (
                "Piensa en el valor que debe tomar "
                "la función cuando x corresponde "
                "a una raíz."
            ),

            "respuesta": None,

            "grafica": True
        },

        # ======================================
        # PASO 2. VERIFICACIÓN DEL INTERVALO
        # ======================================

        {
            "titulo": "Verificación del intervalo inicial",

            "titulo_explicacion": (
                "Explicación del teorema del valor intermedio"
            ),

            "titulo_desarrollo": (
                "Evaluación de los extremos del intervalo"
            ),

            "titulo_alternativa": (
                "Interpretación gráfica del cambio de signo"
            ),

            "titulo_grafica": (
                "Representación gráfica del intervalo inicial"
            ),

            "contenido": (
                "Antes de utilizar el método de bisección "
                "debemos verificar que el intervalo "
                "sea adecuado.\n\n"

                "La función debe ser continua en el "
                "intervalo y sus valores en los extremos "
                "deben tener signos diferentes, salvo "
                "que uno de ellos ya sea una raíz.\n\n"

                "Para comprobar los signos, evaluamos "
                "la función en ambos extremos."
            ),

            "formulas": [
                rf"a={a:g}",
                rf"b={b:g}",
                rf"f({a:g})={fa:.10g}",
                rf"f({b:g})={fb:.10g}",
                rf"f(a)f(b)=({fa:.10g})({fb:.10g})",
                rf"f(a)f(b)={fa * fb:.10g}",

                (
                    r"f(a)f(b)<0"
                    if (fa > 0) != (fb > 0)
                    and fa != 0 and fb != 0
                    else r"f(a)f(b)=0"
                )
            ],

            "conocimiento": (
                "¿Conoces el teorema del valor "
                "intermedio y por qué verificamos "
                "el cambio de signo?"
            ),

            "explicacion_previa": (
                "El teorema del valor intermedio "
                "establece que una función continua "
                "toma todos los valores intermedios "
                "entre los valores de sus extremos.\n\n"

                "Si un extremo tiene un valor negativo "
                "y el otro tiene un valor positivo, "
                "la función necesariamente debe tomar "
                "el valor cero al menos una vez "
                "dentro del intervalo.\n\n"

                "Por eso multiplicamos los resultados "
                "de evaluar ambos extremos.\n\n"

                "Si el producto es negativo, los "
                "valores tienen signos diferentes. "
                "Si uno es cero, ya encontramos una raíz."
            ),

            "formulas_previas": [
                r"f(a)f(b)<0",
                r"\exists\,p\in(a,b):f(p)=0"
            ],

            "alternativa": (
                "Imagina que una persona se encuentra "
                "en el piso -2 de un edificio y necesita "
                "subir hasta el piso 3.\n\n"

                "Si recorre los niveles de manera "
                "continua, necesariamente tendrá "
                "que pasar por el piso 0.\n\n"

                "Algo similar sucede con una función "
                "continua que pasa de un valor negativo "
                "a uno positivo: debe pasar por cero."
            ),

            "pregunta_guiada": (
                f"Evalúa la función en a = {a:g} "
                f"y b = {b:g}.\n\n"

                "Después multiplica ambos resultados. "
                "¿Qué valor obtienes?"
            ),

            "pista": (
                "Sustituye primero el límite inferior "
                "en la función. Después sustituye "
                "el límite superior y multiplica "
                "los dos resultados."
            ),

            "respuesta": fa * fb,

            "grafica": True
        }
    ]

    # ==========================================
    # CASO ESPECIAL: RAÍZ EN UN EXTREMO
    # ==========================================

    if not resultado["tabla"]:

        pasos.append({
            "titulo": "Raíz encontrada en un extremo",

            "titulo_explicacion": (
                "Explicación de la raíz en el intervalo"
            ),

            "titulo_desarrollo": (
                "Comprobación de la raíz encontrada"
            ),

            "titulo_alternativa": (
                "Interpretación de una raíz en un extremo"
            ),

            "titulo_grafica": (
                "Representación gráfica del intervalo"
            ),

            "contenido": (
                "Si alguno de los extremos del intervalo "
                "hace que la función sea igual a cero, "
                "no necesitamos realizar iteraciones."
            ),

            "formulas": [
                rf"p={resultado['raiz']:.10g}",
                rf"f({resultado['raiz']:.10g})=0",
                r"n=0",
                r"E=0"
            ],

            "conocimiento": (
                "¿Comprendes por qué no necesitamos "
                "realizar iteraciones en este caso?"
            ),

            "explicacion_previa": (
                "El objetivo del método es encontrar "
                "un valor que haga que la función "
                "sea igual a cero.\n\n"

                "Si uno de los extremos ya cumple "
                "esta condición, encontramos una raíz "
                "sin necesidad de dividir el intervalo."
            ),

            "alternativa": (
                "Si buscamos una solución de f(x) = x - 2 "
                "en el intervalo [2,4], observamos que "
                "f(2) = 0.\n\n"

                "Por lo tanto, no necesitamos calcular "
                "el punto medio."
            ),

            "pregunta_guiada": (
                "¿Cuál de los extremos del intervalo "
                "hace que la función sea igual a cero?"
            ),

            "pista": (
                "Revisa los resultados obtenidos "
                "al evaluar ambos extremos."
            ),

            "respuesta": resultado["raiz"],

            "grafica": True
        })

        return pasos

    # ==========================================
    # OBTENER LA PRIMERA ITERACIÓN
    # ==========================================

    primera = resultado["tabla"][0]

    p = primera["p"]
    fp = primera["f(p)"]

    numero_teorico = math.log2(
        (b - a) / tolerancia
    )

    # ==========================================
    # PASO 3. CÁLCULO DEL PUNTO MEDIO
    # ==========================================

    pasos.extend([
        {
            "titulo": "Cálculo del punto medio",

            "titulo_explicacion": (
                "Origen de la fórmula del punto medio"
            ),

            "titulo_desarrollo": (
                "Cálculo del primer punto medio"
            ),

            "titulo_alternativa": (
                "Explicación alternativa del punto medio"
            ),

            "titulo_grafica": (
                "Representación gráfica de la función "
                "y el intervalo inicial"
            ),

            "contenido": (
                "El método de bisección consiste en "
                "dividir un intervalo en dos partes "
                "de igual longitud.\n\n"

                "Para realizar esta división necesitamos "
                "calcular el punto medio del intervalo."
            ),

            "formulas": [
                r"p_n=\frac{a_n+b_n}{2}",
                rf"p_1=\frac{{{a:g}+({b:g})}}{{2}}",
                rf"p_1={p:.10g}",
                rf"f(p_1)=f({p:.10g})",
                rf"f(p_1)={fp:.10g}"
            ],

            "conocimiento": (
                "¿Sabes de dónde proviene "
                "la fórmula del punto medio?"
            ),

            "explicacion_previa": (
                "Primero debemos calcular la longitud "
                "total del intervalo.\n\n"

                "Esta longitud se obtiene restando "
                "el límite inferior al límite superior: "
                "b - a.\n\n"

                "Como queremos dividir el intervalo "
                "en dos partes iguales, dividimos "
                "esa longitud entre dos.\n\n"

                "Finalmente, sumamos esta distancia "
                "al límite inferior a para encontrar "
                "el punto medio.\n\n"

                "Al simplificar algebraicamente "
                "obtenemos la fórmula utilizada "
                "en el método de bisección."
            ),

            "formulas_previas": [
                r"d=b-a",
                r"\frac{d}{2}=\frac{b-a}{2}",
                r"p=a+\frac{b-a}{2}",
                r"p=\frac{2a+b-a}{2}",
                r"p=\frac{a+b}{2}"
            ],

            "alternativa": (
                "También podemos interpretar el "
                "punto medio como el promedio "
                "aritmético de dos números.\n\n"

                "Por ejemplo, consideremos "
                "el intervalo [2,8].\n\n"

                "La longitud del intervalo es:\n\n"

                "8 - 2 = 6.\n\n"

                "La mitad de esa longitud es:\n\n"

                "6 / 2 = 3.\n\n"

                "Si comenzamos en 2 y avanzamos "
                "3 unidades, llegamos al número 5.\n\n"

                "Utilizando directamente la fórmula "
                "también obtenemos:\n\n"

                "(2 + 8) / 2 = 5."
            ),

            "pregunta_guiada": (
                f"Utilizando a = {a:g} y b = {b:g}, "
                "¿cuál es el primer punto medio?"
            ),

            "pista": (
                "Suma los dos extremos del intervalo "
                "y divide el resultado entre dos.\n\n"

                "Utiliza la fórmula p = (a + b) / 2."
            ),

            "respuesta": p,

            "grafica": True
        },

        # ======================================
        # PASO 4. NÚMERO DE ITERACIONES
        # ======================================

        {
            "titulo": "Número de iteraciones",

            "titulo_explicacion": (
                "Origen de la fórmula de la cota "
                "del error y uso de los logaritmos"
            ),

            "titulo_desarrollo": (
                "Cálculo del número teórico de iteraciones"
            ),

            "titulo_alternativa": (
                "Ejemplo sencillo del uso de los logaritmos"
            ),

            "titulo_grafica": (
                "Representación del proceso iterativo"
            ),

            "contenido": (
                "En cada iteración del método de "
                "bisección, la longitud del intervalo "
                "se reduce a la mitad.\n\n"

                "Esto permite establecer una cota "
                "para el error absoluto y calcular "
                "cuántas iteraciones son suficientes "
                "para alcanzar la tolerancia solicitada.\n\n"

                "El número calculado corresponde "
                "a una cantidad suficiente de iteraciones. "
                "El algoritmo podría encontrar una raíz "
                "antes de realizar todas ellas."
            ),

            "formulas": [
                r"|p-p_n|\leq\frac{b-a}{2^n}",

                r"\frac{b-a}{2^n}\leq\varepsilon",

                r"2^n\geq\frac{b-a}{\varepsilon}",

                r"\ln(2^n)\geq"
                r"\ln\left(\frac{b-a}{\varepsilon}\right)",

                r"n\ln(2)\geq"
                r"\ln\left(\frac{b-a}{\varepsilon}\right)",

                r"n\geq\frac{"
                r"\ln((b-a)/\varepsilon)"
                r"}{\ln(2)}",

                rf"n\geq\frac{{"
                rf"\ln(({b:g}-({a:g}))/"
                rf"{tolerancia:.8g})"
                rf"}}{{\ln(2)}}",

                rf"n\geq{numero_teorico:.8f}",

                r"N=\max\left("
                r"1,\left\lceil"
                r"\frac{\ln((b-a)/\varepsilon)}"
                r"{\ln(2)}"
                r"\right\rceil\right)",

                rf"N={resultado['iteraciones_teoricas']}"
            ],

            "conocimiento": (
                "¿Sabes de dónde proviene la fórmula "
                "de la cota del error y por qué "
                "utilizamos logaritmos?"
            ),

            "explicacion_previa": (
                "La longitud inicial del intervalo "
                "es b - a.\n\n"

                "Después de realizar una división, "
                "la longitud se reduce a la mitad.\n\n"

                "Si continuamos dividiendo el intervalo, "
                "aparecen potencias sucesivas de 2 "
                "en el denominador.\n\n"

                "La distancia máxima entre la raíz "
                "y la aproximación obtenida en la "
                "iteración n queda acotada por "
                "(b - a) / 2 elevado a n.\n\n"

                "Como queremos que este error sea "
                "menor o igual a la tolerancia, "
                "planteamos una desigualdad.\n\n"

                "El número de iteraciones se encuentra "
                "en el exponente de una potencia. "
                "Por esa razón utilizamos logaritmos "
                "para despejarlo.\n\n"

                "Finalmente redondeamos hacia arriba "
                "porque no podemos realizar una "
                "fracción de una iteración."
            ),

            "formulas_previas": [
                r"L_0=b-a",
                r"L_1=\frac{b-a}{2}",
                r"L_2=\frac{b-a}{2^2}",
                r"L_n=\frac{b-a}{2^n}",
                r"\ln(2^n)=n\ln(2)"
            ],

            "alternativa": (
                "Supongamos que necesitamos encontrar "
                "el exponente n en la ecuación:\n\n"

                "2 elevado a n = 8.\n\n"

                "Aplicamos logaritmos a ambos lados:\n\n"

                "ln(2 elevado a n) = ln(8).\n\n"

                "Por las propiedades de los logaritmos:\n\n"

                "n * ln(2) = ln(8).\n\n"

                "Despejamos n:\n\n"

                "n = ln(8) / ln(2) = 3.\n\n"

                "En el método de bisección utilizamos "
                "este mismo procedimiento para calcular "
                "la cantidad de iteraciones necesarias."
            ),

            "pregunta_guiada": (
                "Utiliza la fórmula del número "
                "de iteraciones y sustituye los "
                "datos del ejercicio.\n\n"

                "¿Cuántas iteraciones enteras "
                "son suficientes para alcanzar "
                "la tolerancia solicitada?"
            ),

            "pista": (
                "Primero calcula la longitud b - a.\n\n"

                "Después divide esa longitud entre "
                "la tolerancia.\n\n"

                "Calcula el logaritmo del resultado "
                "y divídelo entre ln(2).\n\n"

                "Finalmente redondea hacia arriba, "
                "utilizando como mínimo una iteración."
            ),

            "respuesta": resultado["iteraciones_teoricas"],

            "grafica": False
        },

        # ======================================
        # PASO 5. PROCESO ITERATIVO
        # ======================================

        {
            "titulo": "Proceso iterativo",

            "titulo_explicacion": (
                "Explicación de la selección "
                "del nuevo subintervalo"
            ),

            "titulo_desarrollo": (
                "Desarrollo de las iteraciones "
                "y cálculo de los errores"
            ),

            "titulo_alternativa": (
                "Explicación alternativa de la "
                "reducción del intervalo"
            ),

            "titulo_grafica": (
                "Representación gráfica de la bisección"
            ),

            "contenido": (
                "Después de calcular el punto medio, "
                "debemos evaluar la función en ese punto.\n\n"

                "Si encontramos una raíz exacta, "
                "podemos finalizar el procedimiento.\n\n"

                "En caso contrario, identificamos "
                "cuál de los dos subintervalos "
                "conserva el cambio de signo.\n\n"

                "Repetimos el procedimiento hasta "
                "alcanzar la tolerancia solicitada "
                "o el límite de iteraciones."
            ),

            "formulas": [
                r"p_n=\frac{a_n+b_n}{2}",

                r"f(a_n)f(p_n)<0"
                r"\Rightarrow[a_n,p_n]",

                r"f(a_n)f(p_n)>0"
                r"\Rightarrow[p_n,b_n]",

                r"f(p_n)=0"
                r"\Rightarrow p_n\text{ es una raíz}",

                r"E_a=|p_n-p_{n-1}|",

                r"E_r=\left|"
                r"\frac{p_n-p_{n-1}}{p_n}"
                r"\right|",

                r"E_{\mathrm{cota}}="
                r"\frac{b_n-a_n}{2}"
            ],

            "conocimiento": (
                "¿Comprendes cómo se selecciona "
                "el nuevo intervalo y cómo se "
                "calculan los errores?"
            ),

            "explicacion_previa": (
                "**Selección del subintervalo**\n\n"

                "Si f(a) y f(p) tienen signos "
                "diferentes, conservamos el "
                "subintervalo [a,p].\n\n"

                "Si tienen el mismo signo y p "
                "no es una raíz, conservamos "
                "el subintervalo [p,b].\n\n"

                "**Diferencia absoluta entre "
                "aproximaciones**\n\n"

                "Se calcula restando la aproximación "
                "anterior de la aproximación actual "
                "y tomando el valor absoluto.\n\n"

                "**Error relativo aproximado**\n\n"

                "Se obtiene dividiendo la diferencia "
                "absoluta entre el valor absoluto "
                "de la aproximación actual, siempre "
                "que esta sea distinta de cero.\n\n"

                "**Cota del error absoluto**\n\n"

                "Corresponde a la mitad de la longitud "
                "del intervalo actual. Si la función "
                "es continua y el intervalo conserva "
                "una raíz, esta cantidad establece "
                "una cota para el error de la aproximación."
            ),

            "formulas_previas": [
                r"E_a=|p_n-p_{n-1}|",

                r"E_r=\frac{E_a}{|p_n|},"
                r"\quad p_n\neq0",

                r"E_{\mathrm{cota}}="
                r"\frac{b_n-a_n}{2}"
            ],

            "alternativa": (
                "Imagina que buscamos un número "
                "dentro de un intervalo de 0 a 10.\n\n"

                "El punto medio es 5.\n\n"

                "Si sabemos que el número buscado "
                "se encuentra en la segunda mitad, "
                "descartamos el intervalo [0,5] "
                "y conservamos [5,10].\n\n"

                "Después volvemos a calcular "
                "el punto medio del nuevo intervalo.\n\n"

                "Este proceso se repite hasta que "
                "el intervalo sea suficientemente "
                "pequeño y obtengamos la precisión "
                "que necesitamos."
            ),

            "pregunta_guiada": (
                "Realiza las iteraciones restantes "
                "aplicando el método de bisección.\n\n"

                "¿Qué raíz aproximada obtienes?"
            ),

            "pista": (
                "Calcula el punto medio, evalúa "
                "la función y conserva el intervalo "
                "donde se mantiene el cambio de signo.\n\n"

                "Repite el procedimiento y comprueba "
                "la cota del error en cada iteración."
            ),

            "respuesta": (
                resultado["raiz"]
                if resultado["convergencia"]
                else None
            ),

            "grafica": True
        },

        # ======================================
        # PASO 6. CRITERIO DE PARADA
        # ======================================

        {
            "titulo": "Verificación del criterio de parada",

            "titulo_explicacion": (
                "Explicación de la tolerancia "
                "y la cota del error"
            ),

            "titulo_desarrollo": (
                "Comparación de la cota del error "
                "con la tolerancia solicitada"
            ),

            "titulo_alternativa": (
                "Ejemplo sencillo del criterio de parada"
            ),

            "titulo_grafica": (
                "Representación gráfica de la aproximación"
            ),

            "contenido": (
                "Antes de presentar el resultado final "
                "debemos comprobar si la aproximación "
                "satisface el criterio de parada.\n\n"

                "En esta implementación utilizamos "
                "la cota del error absoluto para "
                "determinar cuándo finalizar el método."
            ),

            "formulas": [
                r"E_{\mathrm{cota}}\leq\varepsilon",

                r"E_{\mathrm{cota}}="
                rf"{resultado['cota_error']:.10g}",

                rf"\varepsilon={tolerancia:.10g}",

                (
                    rf"{resultado['cota_error']:.10g}"
                    rf"\leq{tolerancia:.10g}"

                    if resultado["convergencia"]

                    else

                    rf"{resultado['cota_error']:.10g}"
                    rf">{tolerancia:.10g}"
                )
            ],

            "conocimiento": (
                "¿Sabes cuál es la diferencia entre "
                "la tolerancia y la cota del error?"
            ),

            "explicacion_previa": (
                "**Tolerancia**\n\n"

                "Es el límite de error permitido "
                "establecido en el ejercicio.\n\n"

                "**Cota del error**\n\n"

                "Es un límite superior para el error "
                "absoluto de nuestra aproximación, "
                "bajo las condiciones del método.\n\n"

                "No representa necesariamente "
                "el error real, porque normalmente "
                "desconocemos el valor exacto de la raíz.\n\n"

                "Cuando la cota del error es menor "
                "o igual a la tolerancia, podemos "
                "finalizar el método."
            ),

            "formulas_previas": [
                r"|p-p_n|\leq E_{\mathrm{cota}}",
                r"E_{\mathrm{cota}}\leq\varepsilon"
            ],

            "alternativa": (
                "Supongamos que un ejercicio permite "
                "un error máximo de 0.001.\n\n"

                "Si nuestra cota del error es 0.0005, "
                "podemos finalizar porque el límite "
                "obtenido es menor al permitido.\n\n"

                "En cambio, si la cota es 0.005, "
                "debemos continuar realizando "
                "iteraciones."
            ),

            "pregunta_guiada": (
                "Utilizando el intervalo de la última "
                "iteración, calcula la mitad de "
                "su longitud.\n\n"

                "¿Cuál es la cota del error obtenida?"
            ),

            "pista": (
                "Resta el límite inferior al límite "
                "superior del último intervalo "
                "y divide el resultado entre dos.\n\n"

                "Si encontraste una raíz exacta, "
                "el algoritmo registra una cota "
                "igual a cero."
            ),

            "respuesta": resultado["cota_error"],

            "grafica": False
        }
    ])

    return pasos
