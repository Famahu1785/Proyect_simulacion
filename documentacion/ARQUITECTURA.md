# Notas técnicas de NumLab

## Persistencia

`database.almacen` es la única capa de acceso desde la interfaz. `NUMLAB_DB_PATH` permite ubicar la base fuera del repositorio. Cada operación usa `sqlite3` con parámetros y transacciones contextuales; las referencias foráneas están activadas por conexión. `inicializar()` crea de forma idempotente el esquema:

- `ejercicios`: consulta, método, resultado JSON, estado y fecha.
- `preferencias`: pares clave/valor JSON.
- `ejercicios_practica`: enunciado, tema, nivel y referencia de respuesta.
- `intentos_practica`: respuesta y resultado, con FK al ejercicio.
- `conocimiento`: registros tipados, búsqueda FTS5 y fallback léxico parametrizado.
- `conversaciones`, `mensajes_chat`, `resoluciones_chat`: mensajes y resultados ligados a identificadores; `003_conversaciones.sql` los crea sin borrar registros previos.

El chat vuelve a abrir la conversación actualizada más recientemente y permite cambiar a otras desde el selector. Los resultados se guardan como JSON; los controles de tutoría actualizan el progreso de la resolución.

Respaldar con la aplicación detenida, copiando la base SQLite. No se guardan materiales personales dentro de la base: los documentos quedan en `material/local/`.

## Motor matemático

`utilidades.expresiones` valida expresiones con el árbol AST y una lista explícita de operadores, símbolos y funciones. `metodos.numericos` contiene los algoritmos sin dependencias de Streamlit. Los datos de ajuste se resuelven didácticamente mediante ecuaciones normales y Gauss con pivoteo; `numpy.linalg.lstsq` comprueba los coeficientes en la matriz de diseño original, evitando que la demostración sea el único control numérico.

`asistente.ecuaciones` normaliza una gramática acotada y valida expresiones mediante AST. `extraer_ecuaciones` procesa igualdades simples en líneas separadas; `asistente.modelado_fisico` construye dependencias simbólicas recursivas, sustituye parámetros y crea un residual unidimensional. Este enrutamiento no requiere que el modelo exista en SQL, pero el sistema debe reducirse a una incógnita escalar y el solucionador integrado usa bisección. Los casos que no se reducen informan las ecuaciones y variables detectadas.

Los métodos de intervalos verifican cambio de signo y finitud. Newton requiere derivada no nula; secante verifica denominadores. La cota de bisección solo se informa donde aplica. Otros métodos usan error entre iteraciones/residuo y no presentan este valor como garantía universal.

## Sistema pedagógico

El tutor existente genera pasos aritméticos mediante AST y tiene modalidades directa/guiada. La calculadora simbólica usa SymPy para resultados, pero no inventa pasos algebraicos que no puede demostrar. Cada pantalla de métodos añade la fórmula del algoritmo, una tabla de iteraciones cuando aplica, exportación CSV y mensajes de convergencia. El modo guiado todavía no se generaliza a todos los métodos.

Las conversaciones guardan mensajes por separado de sus resoluciones. Cambiar de modalidad retoma el resultado ligado y conserva su registro; el progreso local almacena paso, validación, conocimiento previo, explicación alternativa y finalización.

## Gráficas

`graficar_biseccion_interactiva` representa la función y añade un deslizador Plotly que actualiza el punto medio y los extremos de cada iteración. Zoom, desplazamiento y restablecimiento de vista usan la barra de Plotly. No sustituye un entorno de geometría dinámica ni transfiere todavía todos los objetos al visualizador general.

## Ejecución local

Streamlit está enlazado a `127.0.0.1`, telemetría desactivada y los gráficos se construyen localmente. Sin dependencias descargadas previamente, la instalación requiere acceso a los paquetes; el uso normal posterior no requiere conexión.
