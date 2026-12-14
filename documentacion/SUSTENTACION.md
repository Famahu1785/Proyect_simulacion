# Guía de sustentación de NumLab

## Presentación del proyecto

NumLab es una aplicación local para practicar matemáticas y métodos de Simulación y Computación Numérica. Su aporte combina algoritmos reproducibles, procedimientos, práctica, gráficas y almacenamiento local. El tutor usa reglas y analizadores limitados; no es un servicio de inteligencia artificial generativa.

### Problema y objetivo

Resolver un resultado no siempre permite entender cómo se obtuvo. NumLab reúne herramientas para ingresar problemas compatibles, consultar pasos, trabajar con métodos numéricos, comprobar resultados y visualizar datos. El objetivo es apoyar el estudio sin reemplazar las explicaciones del curso ni asumir que cualquier enunciado puede interpretarse automáticamente.

### Demostración inicial

1. Iniciar el entorno virtual y abrir NumLab en `http://127.0.0.1:8501`.
2. Recorrer las nueve secciones desde el menú lateral.
3. En el chat, probar `Calcula 8 + 2 * (5^2 - 3)`. El resultado es 52.
4. Mostrar las modalidades disponibles y explicar que su cobertura depende del tipo de ejercicio.
5. Abrir la calculadora para introducir datos en un formulario específico.

## Motor matemático y métodos numéricos

Los métodos se implementan como funciones Python independientes de la interfaz y se exponen desde un registro central. Para cada cálculo se deben explicar sus datos, hipótesis, tolerancia y criterio de parada. El residuo observado y una cota teórica del error son cantidades diferentes.

### Ejemplos verificados para la demostración

**Bisección.** Resolver `x^2 - 5 = 0` en `[2,3]` con tolerancia `10^-6`. La raíz positiva es `sqrt(5) ≈ 2.23606798`. El intervalo es continuo y sus extremos tienen signos opuestos. La implementación realiza 20 iteraciones para que la cota de la última aproximación sea aproximadamente `9.5367·10^-7`, menor que la tolerancia.

**Modelo de caída con resistencia lineal.** Para `m=80 kg`, `t=10 s`, `v=40 m/s` y `g=9.81 m/s²`, usar `v(t)=(g*m/c)*(1-exp(-c*t/m))`. Bisección obtiene `c ≈ 17.3875312 kg/s`. Al sustituir el valor en el modelo, la diferencia entre velocidad calculada y observada es del orden de `10^-9 m/s` en el entorno probado. El dato de gravedad es explícito en este ejemplo.

**Interpolación.** Los puntos `(0,1)`, `(1,3)` y `(2,7)` producen `P(x)=x²+x+1`. Sustituir cada abscisa recupera los tres datos.

**Ajuste lineal.** Los puntos `(1,3)`, `(2,5)`, `(3,7)`, `(4,9)` y `(5,11)` producen `y=1+2x`, con residuos numéricos cercanos a cero. La interfaz muestra ecuaciones normales, eliminación de Gauss y la comparación de coeficientes con `numpy.linalg.lstsq`.

**Ajuste exponencial.** Los puntos `(0,2)`, `(1,4)`, `(2,8)`, `(3,16)` se ajustan como `y=2*exp(ln(2)*x)`. Se linealiza con logaritmo y se comprueba que los datos `y` sean positivos.

**Discontinuidad.** En `f(x)=1/(x-1.1)` sobre `[0,2]` hay cambio de signo, pero la función no es continua en todo el intervalo. NumLab debe rechazar ese intervalo para bisección; el cambio de signo por sí solo no demuestra que exista una raíz.

## Arquitectura, persistencia y conclusiones

Streamlit organiza la interfaz local. La interpretación segura y el motor matemático se separan de los formularios. SymPy cubre operaciones simbólicas; NumPy apoya los cálculos y comprobaciones numéricas; Plotly muestra gráficas. SQLite conserva mensajes, resoluciones, preferencias, historial y progreso en el equipo.

La biblioteca contiene registros idempotentes sobre métodos, conceptos, fórmulas, condiciones y ejemplos. El contenido nuevo se declara como matemáticas estándar, sin atribuirlo a materiales docentes que no estén disponibles. Los documentos del estudiante permanecen en `material/local/` y no se suben al repositorio.

### Distribución temática para la exposición

1. **Presentación, objetivo y funcionamiento general:** problema académico, navegación, modalidades y demostración breve.
2. **Motor matemático y métodos numéricos:** entradas, algoritmos, criterios de parada, ajustes, ecuaciones normales y verificación.
3. **Arquitectura, almacenamiento, visualización y conclusiones:** módulos, SQLite, gráficas, privacidad, límites y trabajo futuro.

Estos son temas de exposición, no una asignación de integrantes o de tareas realizadas.

### Limitaciones que conviene comunicar

- La interpretación del chat se restringe a formatos y problemas compatibles; para el resto se usan formularios.
- Los métodos de la calculadora no comparten todos el flujo pedagógico guiado.
- El contenido simbólico puede no mostrar todas las transformaciones algebraicas.
- La lectura de PDF requiere texto extraíble; no se incluye OCR.
- La solución de ecuaciones generales, el análisis automático de raíces múltiples y la interpretación de unidades no son universales.
- No hay autenticación, servicio externo ni sincronización en la nube.

### Preparación antes de sustentar

- Ejecutar `python -m pytest pruebas/ -q -p no:cacheprovider` y `python -m pip check`.
- Tener a mano los tres archivos de casos manuales de `pruebas/`.
- Usar los valores de ejemplo anteriores y explicar sus hipótesis.
- No afirmar que una consulta funciona en el chat solo porque un cálculo equivalente existe en la calculadora.
- No mostrar documentos privados ni la base de datos local.
