INSERT OR IGNORE INTO conocimiento
(id,tipo,titulo,contenido,etiquetas,metadata_json,fuente,estado)
VALUES
('modelo.caida_resistencia_lineal','modelo','Caída con resistencia lineal del aire',
 'Modelo de velocidad v(t)=(g*m/c)*(1-exp(-c*t/m)). Supone g constante, masa constante, resistencia proporcional a la velocidad y velocidad inicial cero. Para identificar c con una velocidad observada se resuelve el residuo del modelo menos la velocidad objetivo. Restricciones: g,m,t,c positivos y 0<v<g*t.',
 'paracaidista paracaídas caída libre aire resistencia arrastre coeficiente c modelo lineal velocidad terminal física',
 '{"handler":"caida_resistencia_lineal","ecuacion":"v(t)=(g*m/c)*(1-exp(-c*t/m))","variables":{"g":{"unidad":"m/s^2","significado":"aceleración de la gravedad"},"m":{"unidad":"kg","significado":"masa"},"c":{"unidad":"kg/s","significado":"coeficiente de resistencia lineal"},"t":{"unidad":"s","significado":"tiempo"},"v":{"unidad":"m/s","significado":"velocidad observada"}},"supuestos":["resistencia proporcional a la velocidad","g constante","velocidad inicial cero"]}',
 'Modelo matemático estándar; no hay apuntes del profesor en el repositorio','revisado'),
('concepto.residuo_modelado','concepto','Función residual en identificación de parámetros',
 'Para estimar un parámetro, se define f(p)=predicción_del_modelo(p)-valor_observado. Una solución de f(p)=0 hace coincidir la predicción y la observación dentro de la tolerancia numérica.',
 'residuo residual modelo parámetro observación ecuación raíz',
 '{"formula":"f(p)=modelo(p)-observacion"}','Conocimiento matemático estándar','revisado'),
('metodo.biseccion','metodo','Método de bisección',
 'El método requiere una función continua en el intervalo y valores finitos de signo opuesto en sus extremos. Toma el punto medio, conserva el subintervalo con cambio de signo y se detiene cuando la mitad de la longitud del intervalo es menor o igual que la tolerancia.',
 'bisección biseccion raiz raíz intervalo cambio signo continuidad cota error punto medio convergencia',
 '{"formula":"p=(a+b)/2","cota":"(b-a)/2","handler":"biseccion"}','Conocimiento matemático estándar','revisado'),
('teorema.valor_intermedio','teorema','Teorema del valor intermedio aplicado a raíces',
 'Si f es continua en [a,b] y f(a) y f(b) tienen signos opuestos, existe al menos una raíz en (a,b). El cambio de signo por sí solo no basta: también se necesita continuidad en todo el intervalo.',
 'teorema valor intermedio continuidad cambio signo raíz bisección',
 '{}','Conocimiento matemático estándar','revisado');
