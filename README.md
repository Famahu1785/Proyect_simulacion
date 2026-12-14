# NumLab

NumLab es una aplicación educativa local para estudiar matemáticas y métodos de Simulación y Computación Numérica. Calcula sin conexión, presenta procedimientos y gráficas, mantiene historial y preferencias en SQLite y dispone de una biblioteca de conocimiento consultable. **La IA externa está desactivada**. La interpretación es local y basada en reglas: contempla expresiones escalares, bisección y un modelo de caída con resistencia lineal; no comprende enunciados arbitrarios.

## Equipo del proyecto

| N.º | Integrante | Código | Correo electrónico |
|---:|---|---|---|
| 1 | Jhoan Fabricio Hurtado Marin | 2024-59-47 | hurtado.jhoan@correounivalle.edu.co |
| 2 | Juan Stevan Cruz | 202459437 | juan.stevan.cruz@correounivalle.edu.co |
| 3 | Sebastián Cucalón Astorquiza | 202477344 | sebastian.cucalon@correounivalle.edu.co |

## Instalación e inicio rápido en Windows

Requiere Python 3.12. Ejecuta la instalación desde la carpeta `Proyect_simulacion` (dentro de `Proyect`):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\iniciar_numlab.bat
```

Para iniciar desde la carpeta superior `Proyect`, usa esta ruta:

```powershell
.\Proyect_simulacion\.venv\Scripts\python.exe -m streamlit run .\Proyect_simulacion\app.py
```

El error `python.exe no se reconoce` al ejecutar `.\.venv...` desde `Proyect` ocurre porque el entorno virtual está dentro de `Proyect_simulacion`. Usa el comando anterior, o cambia primero a esa carpeta con `cd .\Proyect_simulacion` y ejecuta el comando corto.

Si PowerShell ya está dentro de `Proyect_simulacion`, el comando corto es:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Streamlit escucha en `127.0.0.1:8501`; durante el uso normal no se necesita internet. La descarga inicial de paquetes sí requiere acceso a un índice de paquetes. Telemetría de uso desactivada en `.streamlit/config.toml`.

## Funcionalidades disponibles

- **Asistente:** operaciones aritméticas, ecuaciones escalares y sistemas de definiciones auxiliares por bisección. Puede reducir sistemas escritos como una ecuación por línea, por ejemplo `U = 3*q + 2`, `W = sqrt(U+4)`, `F = exp(-q/2)+W`, `F = 5`; también identifica ciclos y restricciones simples de dominio. Incluye un modelo de caída con resistencia lineal, respuesta inmediata, directa y guiada. La interpretación es local y basada en reglas.
- **Conversaciones:** guarda mensajes, ejercicios, resultados y estado pedagógico en SQLite; permite cambiar entre conversaciones guardadas y retomar un resultado en otra modalidad sin borrar el original.
- **Biblioteca matemática:** búsqueda local por texto de conceptos, métodos, teoremas y modelos iniciales. El modelo contextual consulta esta biblioteca; sus registros orientan la selección, mientras los valores se calculan con algoritmos Python.
- **Calculadora simbólica:** evaluación, ecuaciones escalares, derivadas, integrales indefinidas/definidas, límites laterales y al infinito, factorización, simplificación y series de Taylor. SymPy puede no exponer pasos pedagógicos completos; en esos casos NumLab muestra el resultado simbólico y declara esa limitación.
- **Métodos numéricos:** bisección, Newton-Raphson, secante, falsa posición, Taylor/Maclaurin, interpolación de Lagrange, diferencias divididas, ajuste lineal por mínimos cuadrados, ajuste exponencial linealizado, conversión de bases, análisis de error, redondeo/truncamiento y sistema lineal por Gauss con pivoteo.
- **Ajuste lineal:** presenta ecuaciones normales, sumatorias, pasos de eliminación de Gauss, residuos y R². Contrasta con `numpy.linalg.lstsq`, que es más estable numéricamente.
- **Ajuste exponencial:** ajusta `y=a·e^(bx)` mediante `ln(y)=ln(a)+bx`; exige y positivas. El criterio minimiza residuos en escala logarítmica.
- **Visualización:** funciones 2D, superficies `z=f(x,y)` y gráfica de bisección con deslizador por iteración, extremos del intervalo y punto medio; Plotly permite zoom y desplazamiento.
- **Repaso:** genera ejercicios paramétricos en 11 familias: aritmética, raíces, Taylor, bases, error, interpolación, sistema lineal, ajuste lineal, derivadas e integrales. Registra los intentos y ofrece modalidad guiada o directa.
- **Material:** guarda PDF/TXT localmente, permite leer PDF con PyMuPDF y buscar texto extraíble con referencia de página. No hace OCR ni búsqueda semántica.
- **Historial y ajustes:** SQLite persistente para historial, preferencias e intentos; búsqueda, filtro, borrado individual, confirmación al limpiar y exportación CSV. Temas oscuro/claro/alto contraste, acento, texto y fórmula configurables, unidad angular, tolerancia, iteraciones, modalidad y reducción de animaciones. Se puede descargar respaldo SQLite y restaurar las preferencias.

## Sintaxis matemática

Usa `^` o `**` para potencias; `pi`, `e`, `sqrt(...)`, `sin`, `sen`, `cos`, `tan`, `asin`, `acos`, `atan`, `ln`, `exp` y `abs`. Los ángulos trigonométricos se interpretan en radianes. La calculadora trabaja con una variable `x`; las superficies usan `x` y `y`. La interpretación se valida con AST controlado; no se ejecutan instrucciones Python del usuario.

En el asistente puedes probar, por ejemplo: `Paracaidista de 80 kg alcanza 40 m/s después de 10 segundos; calcula c por bisección`, `Resuelve f(x)=x-2^(-x)=0 en [0,1] con tolerancia 10^(-5)`, o un sistema con definiciones auxiliares escritas una por línea y una instrucción explícita de la incógnita. Para otros métodos, utiliza **Calculadora numérica** con sus formularios.

## Arquitectura

```text
app.py                    navegación Streamlit
asistente/                interpretación y tutor local
matematicas/              aritmética simbólica y procedimiento AST
metodos/                  algoritmos numéricos y registro central
modelado/                 gráficas 2D/3D
interfaz/                 páginas y estilos
database/                 conexión, migraciones, semillas y repositorios SQLite
material/                 material académico local del usuario
pruebas/                  pruebas unitarias y de integración
```

Los algoritmos residen en Python; `metodos/registro.py` centraliza la disponibilidad de métodos para ampliar la calculadora.

## Base de datos local

NumLab crea automáticamente la base SQLite al abrir la aplicación; no hay que ejecutar scripts SQL ni instalar un servidor. Por defecto se guarda en `database/numlab.sqlite3`. La variable de entorno `NUMLAB_DB_PATH` permite elegir otra ubicación. SQLite activa claves foráneas y almacena:

- `ejercicios`: consultas, resultados y estado de resolución.
- `preferencias`: ajustes de apariencia y cálculo.
- `ejercicios_practica`: ejercicios generados y sus respuestas de referencia.
- `intentos_practica`: respuestas registradas y resultado de cada intento.
- `conocimiento`: conceptos, métodos, teoremas, modelos y reglas con búsqueda de texto completo cuando SQLite la admite.
- `conversaciones`, `mensajes_chat`, `resoluciones_chat`: chats, mensajes y resultados con su modalidad y progreso local.

Las migraciones SQL están en `database/migrations/` y el contenido inicial en `database/seeds/`. La semilla actual contiene cuatro registros: el modelo de resistencia lineal, el concepto de residual, bisección y el teorema del valor intermedio. Para ampliar la biblioteca, agrega registros versionados mediante nuevas semillas/migraciones o usa `database.conocimiento.agregar_conocimiento`; el contenido se trata como datos, nunca como código ejecutable.

Para respaldar los datos, cierra NumLab y copia `database/numlab.sqlite3`. También puedes descargar una copia desde **Ajustes y accesibilidad**. Los PDF y TXT se guardan como archivos en `material/local/`, no dentro de SQLite.

## Datos, privacidad y respaldo

Historial, ajustes y progreso permanecen en el equipo. PDF/TXT se guardan en `material/local/`. Estas carpetas y bases locales no deben agregarse al repositorio. Para una copia completa, cierra la aplicación y copia la base SQLite y `material/local/`. No existe autenticación, llamada a API ni servicio externo.

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest pruebas/ -q -p no:cacheprovider
```

Las pruebas cubren regresión de aritmética/bisección, enunciados del modelo físico, sistemas con variables auxiliares, ciclos, chats con varios ejercicios, cambio de modalidad, persistencia en SQLite temporal y gráficas por iteración. La cifra se actualiza al ejecutar el comando indicado.

### Casos manuales para copiar y pegar

- [100 consultas para el chat](pruebas/ejercicios_chat_100.txt), separadas entre capacidades actuales y pruebas de límites pendientes.
- [48 casos de la calculadora matemática y numérica](pruebas/casos_calculadora.txt), organizados según los campos de sus formularios.
- [40 casos del visualizador 2D y 3D](pruebas/casos_visualizador_graficas.txt), con expresiones y rangos para cada gráfica.

## Alcance y limitaciones conocidas

El analizador de sistemas acepta actualmente igualdades simples cuyo miembro izquierdo sea un símbolo y que aparezcan en líneas separadas; resuelve una incógnita escalar mediante bisección. La selección automática de raíces múltiples, los sistemas generales de varias incógnitas, la extracción libre de ecuaciones desde prosa, el cambio conversacional a Newton/secante y la conversión general de unidades todavía no están implementados. Las relaciones auxiliares con ciclos se rechazan explícitamente. La modalidad guiada y la tutoría conversacional no están disponibles para todos los métodos. Tampoco hay IA externa, OCR, lectura semántica de documentos, curvas paramétricas 3D ni importación de datasets CSV. El repaso usa plantillas de 11 familias y aún no tiene un banco completo de ejercicios de ingeniería. Las explicaciones simbólicas de integrales y límites pueden no incluir todas las transformaciones pedagógicas. Las fórmulas del curso se basan en convenciones estándar, no en apuntes particulares del profesor.

## Desarrollo

No hay autenticación ni telemetría. No se ha incluido proveedor IA ni dependencia de fuentes/CDN. Para añadir un método: implementa y valida el algoritmo en `metodos/`, regístralo en `metodos/registro.py`, agrega su formulario en `interfaz/secciones.py` y cubre entradas válidas, inválidas y límites en `pruebas/`.
