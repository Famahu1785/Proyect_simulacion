# NumLab 1.0.0

NumLab es una aplicación educativa local para apoyar el aprendizaje de matemáticas y de **Simulación y Computación Numérica**. Reúne un tutor de alcance acotado, una calculadora simbólica, métodos numéricos, práctica, gráficas y almacenamiento local. La aplicación **no usa IA generativa ni servicios externos**: las expresiones se validan y los cálculos se realizan con algoritmos locales.

## Información académica

| Campo | Información |
|---|---|
| Universidad | Universidad del Valle |
| Programa | Ingeniería de Sistemas |
| Asignatura | Simulación y Computación Numérica |
| Periodo | 2026-2 |
| Versión | 1.0.0 |
| Créditos de la asignatura | No indicados en la información del proyecto; confirmar con el programa del curso |

## Equipo

| N.º | Integrante | Código estudiantil | Correo institucional |
|---:|---|---|---|
| 1 | Jhoan Fabricio Hurtado Marin | 2024-59-47 | hurtado.jhoan@correounivalle.edu.co |
| 2 | Juan Stevan Cruz | 202459437 | juan.stevan.cruz@correounivalle.edu.co |
| 3 | Sebastián Cucalón Astorquiza | 202477344 | sebastian.cucalon@correounivalle.edu.co |

El repositorio no contiene un archivo de licencia ni una distribución documentada de tareas entre integrantes. No se asignan aquí contribuciones individuales ni se declara una licencia que el equipo no haya definido.

## Objetivo

Facilitar la resolución y comprensión de ejercicios numéricos mediante algoritmos reproducibles, procedimientos verificables, práctica y visualizaciones interactivas que funcionen localmente.

### Objetivos específicos

- Resolver expresiones y problemas compatibles con el alcance declarado del tutor.
- Implementar y comparar métodos numéricos usados en el curso.
- Mostrar datos, fórmulas, iteraciones, errores o residuos y verificaciones pertinentes.
- Ofrecer ejercicios paramétricos y representaciones 2D y 3D.
- Conservar conversaciones, preferencias e historial en SQLite local.

## Secciones de la aplicación

| Sección | Uso |
|---|---|
| Inicio | Navegación y acceso a las herramientas |
| Resolver ejercicios | Chat local con respuesta inmediata, solución directa o guiada para los casos admitidos |
| Repasar y practicar | Ejercicios paramétricos en familias de matemáticas y métodos numéricos |
| Calculadora numérica | Formularios simbólicos y de métodos numéricos |
| Visualizador 2D y 3D | Superposición de hasta ocho funciones, superficies y procedimientos disponibles |
| Material de apoyo | Lectura y búsqueda local en PDF con texto y archivos TXT; sin OCR |
| Biblioteca matemática | Búsqueda textual de conceptos, métodos, fórmulas, reglas y ejemplos locales |
| Historial | Búsqueda, filtrado, exportación y borrado del historial local |
| Ajustes y accesibilidad | Tema, contraste, tamaños, espaciado, animación, ángulos y tolerancias |

## Asistente y calculadora

El chat y la calculadora comparten algoritmos, pero aceptan entradas distintas. El **chat** interpreta una cobertura limitada de expresiones, ecuaciones escalares, bisección, algunos sistemas de definiciones auxiliares y el modelo de caída con resistencia lineal. Puede pedir los datos faltantes que reconoce. No es un intérprete universal de lenguaje natural ni ejecuta todos los métodos solicitados en una conversación.

La **calculadora** dispone de formularios para cálculo simbólico y para los métodos listados abajo. En los problemas numéricos, los formularios permiten especificar parámetros que el chat aún no interpreta con fiabilidad.

| Capacidad | Chat | Calculadora/formulario | Solución guiada |
|---|---|---|---|
| Aritmética y expresiones | Sí, en formatos compatibles | Sí | Para operaciones compatibles |
| Bisección y ecuaciones escalares | Sí, en formatos compatibles | Sí | Sí, para ejercicios compatibles |
| Modelo de caída con resistencia lineal | Sí, con datos suficientes | Sí, mediante sus entradas disponibles | Procedimiento guiado disponible |
| Newton, secante y falsa posición | No como flujo contextual verificado | Sí | No para todos los métodos |
| Taylor, Maclaurin, interpolación y ajustes | No como flujo contextual verificado | Sí | No para todos los métodos |
| Sistemas lineales y no lineales | No como flujo conversacional general | Sí | No para todos los métodos |
| Derivadas, integrales, límites y álgebra simbólica | No como lenguaje libre del chat | Sí, con SymPy | El detalle pedagógico puede ser parcial |

### Métodos y herramientas numéricas

El registro central `metodos/registro.py` contiene catorce entradas: bisección, Newton-Raphson, secante, falsa posición, Taylor/Maclaurin, interpolación de Lagrange, diferencias divididas, ajuste lineal por mínimos cuadrados, ajuste exponencial linealizado, conversión de bases, análisis del error, redondeo/truncamiento, Gauss con pivoteo parcial y Newton para sistemas no lineales.

El ajuste lineal muestra las ecuaciones normales, operaciones de Gauss, predicciones y residuos, y se contrasta con `numpy.linalg.lstsq`. El ajuste exponencial usa `ln(y)=ln(a)+b*x`, exige datos `y` positivos y minimiza residuos en escala logarítmica. Las medidas en escala original y transformada se presentan por separado. `R²` no se define cuando la variación total de los datos es cero.

El visualizador 2D acepta varias expresiones, una por línea, y permite ocultar curvas con la leyenda. Los puntos fuera del dominio se dejan como huecos cuando SymPy puede detectarlos; Plotly ofrece zoom, desplazamiento y restablecimiento de vista. También se conservan las superficies 3D y la gráfica iterativa de bisección.

## Arquitectura

```mermaid
flowchart LR
    U[Estudiante] --> UI[Interfaz Streamlit]
    UI --> C[Chat y tutor local]
    UI --> F[Formularios de cálculo]
    C --> I[Interpretación segura]
    I --> M[Métodos y expresiones Python]
    F --> M
    M --> G[Gráficas Plotly]
    UI --> DB[(SQLite local)]
    C --> DB
    DB --> K[Biblioteca y persistencia]
```

| Módulo | Responsabilidad |
|---|---|
| `app.py`, `interfaz/` | Navegación, formularios, chat, resultados y accesibilidad |
| `asistente/` | Interpretación local, problema estructurado y flujo pedagógico |
| `matematicas/`, `utilidades/` | Cálculo simbólico y análisis de expresiones con AST controlado |
| `metodos/` | Algoritmos numéricos y registro común |
| `modelado/` | Gráficas 2D/3D e iteraciones |
| `database/` | Conexión, migraciones, semillas y repositorios SQLite |
| `pruebas/` | Pruebas automatizadas y bancos manuales |

Python ofrece bibliotecas matemáticas y permite ejecutar los algoritmos localmente. Streamlit proporciona una interfaz interactiva sin desplegar un servidor propio. SymPy apoya las operaciones simbólicas; NumPy los cálculos numéricos y la comprobación de ajustes; Plotly las gráficas; SQLite conserva datos en un archivo local sin requerir un servicio de base de datos.

## Requisitos e instalación en Windows

Se verificó el proyecto en Python 3.12. Desde la carpeta `Proyect_simulacion`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\iniciar_numlab.bat
```

También puedes ejecutar:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Si PowerShell está en la carpeta superior `Proyect`, usa:

```powershell
.\Proyect_simulacion\.venv\Scripts\python.exe -m streamlit run .\Proyect_simulacion\app.py
```

La aplicación escucha en `http://127.0.0.1:8501`. El uso normal no requiere conexión a internet; la instalación inicial de paquetes sí requiere acceso a un índice de paquetes.

## Base de datos y biblioteca matemática

La aplicación inicializa SQLite automáticamente en `database/numlab.sqlite3`; `NUMLAB_DB_PATH` permite configurar otra ruta. Se guardan historial, preferencias, práctica, conversaciones, mensajes, resoluciones y conocimiento. Las claves foráneas están activadas. Las migraciones versionadas se encuentran en `database/migrations/` y la semilla es idempotente.

La semilla versionada contiene **92 registros**: los cuatro iniciales y 88 registros adicionales sobre sistemas de numeración, cifras significativas, errores, métodos de raíces, convergencia, Taylor/Maclaurin, interpolación, mínimos cuadrados, ecuaciones normales, Gauss, residuos y ajustes. El contenido se identifica como síntesis matemática estándar; no se atribuye al profesor ni a apuntes que no estén en el repositorio. `INSERT OR IGNORE` evita duplicar o sobrescribir registros con el mismo identificador.

Para hacer una copia completa, cierra NumLab y copia `database/numlab.sqlite3` y `material/local/`. La interfaz también permite descargar una copia de la base. Historial, documentos y ajustes no se envían a servicios externos. Las carpetas de datos locales están excluidas del repositorio.

## Pruebas

Con el entorno virtual activo:

```powershell
.\.venv\Scripts\python.exe -m pytest pruebas/ -q -p no:cacheprovider
.\.venv\Scripts\python.exe -m pip check
```

Los archivos de pruebas manuales están en `pruebas/`:

- [`ejercicios_chat_100.txt`](pruebas/ejercicios_chat_100.txt): consultas para el asistente y sus límites.
- [`casos_calculadora.txt`](pruebas/casos_calculadora.txt): casos organizados por formulario.
- [`casos_visualizador_graficas.txt`](pruebas/casos_visualizador_graficas.txt): funciones, rangos y superficies.

La suite automatizada valida persistencia, métodos, interpretación, cambio de modalidad, múltiples consultas, navegación de las nueve secciones y que el chat no revele un resultado guiado pendiente al iniciar otro ejercicio. También se prueba que bisección rechace intervalos con discontinuidades detectables.

Última ejecución de cierre: 81 pruebas aprobadas y `pip check` sin dependencias rotas. Las pruebas manuales de los bancos TXT deben ejecutarse por el equipo antes de la sustentación.

## Privacidad, licencia y alcance

No hay autenticación, telemetría, proveedor de IA, OCR ni sincronización en la nube. Los PDF escaneados sin texto extraíble no se pueden buscar. Las explicaciones de algunas operaciones simbólicas pueden mostrar el resultado sin desarrollar todas las transformaciones. El análisis de ecuaciones auxiliares se limita a casos compatibles con la gramática implementada y una incógnita escalar; los sistemas generales de varias incógnitas se resuelven mediante el formulario correspondiente. El chat no ofrece la cobertura de todos los formularios y la solución guiada no aplica a todos los métodos.

Una licencia de distribución no está especificada en este repositorio; el equipo debe acordarla antes de redistribuir el proyecto como software con licencia abierta.

## Documentación

- [Arquitectura y decisiones técnicas](documentacion/ARQUITECTURA.md)
- [Guía para la sustentación y demostración](documentacion/SUSTENTACION.md)

Para agregar un método, implementa y valida el algoritmo en `metodos/`, regístralo en `metodos/registro.py`, incorpora un formulario si corresponde y añade pruebas. Para agregar conocimiento, añade filas idempotentes con identificadores nuevos a la semilla; registra una fuente verificable cuando se utilice material académico específico.
