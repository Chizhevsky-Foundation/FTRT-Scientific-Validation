# Prueba fuera de muestra del detector de geometría FTRT

Lanzada la noche del 23 al 24-12-2026 con el «Sí, si crees que es
necesario» de Benjamín, preregistrada en
`PREREGISTRO-FUERA-DE-MUESTRA.md` antes de descargar datos nuevos.
Diseño idéntico al contraste por era: GST Kp ≥ 5 + FLR X, controles
caso-cruce misma era 3:1 (30-365 días, mes ±1, sin evento en ±15 días),
definiciones/orbes sin tocar, ventana ±3 días, permutación de signos
20.000, Bonferroni ×4, SSN SILSO como covariable, semilla 20261224.
Script: `src/geometria/fuera_de_muestra.py`; datos:
`data/geometria/eventos_fuera_de_muestra.csv`,
`results/geometria/fuera_de_muestra_datos.csv`,
`results/geometria/resultados_fuera_de_muestra.json`.

**Resultado en una frase, sin maquillar:** la tensión T sobrevive fuera
de muestra con efecto incluso mayor que en entrenamiento, pero las
figuras de tensión **no** son más frecuentes en eventos, así que según
los criterios preregistrados la hipótesis en esta forma **cae**: pasa
(a) y (c), falla (b). Lo que sobrevive es la magnitud continua T, no la
figura discreta; y con n = 40 y 26 eventos sin control, ni lo uno ni lo
otro es palabra final.

## Datos

- Periodo pedido 2025-01-01 a 2026-12-24; eventos DONKI obtenidos
  hasta **2026-10-31** (sin eventos primarios en nov-dic 2026 en el
  catálogo descargado; rango real declarado).
- 66 días de evento únicos (42 GST, 31 FLR X, con solape); **40 con
  controles** y 26 sin pool suficiente dentro del periodo (límite
  serio: pool restringido a 2 años y mes ±1 deja fuera el 39 %).
  120 controles, distancia mediana 179 días.
- SSN suavizado SILSO disponible hasta 2026-05-15; después, último
  valor arrastrado, como se preregistró.

## Contraste primario (diferencia emparejada, ventana ±3 días)

| Variable | Evento | Control | Dif. | d pareada | AUC | p perm. | p Bonf.×4 |
|---|---|---|---|---|---|---|---|
| Tensión T | 0,0241 | 0,0215 | +0,00258 | +0,46 | 0,741 | 0,0070 | **0,028** |
| Coherencia C | 0,676 | 0,733 | −0,057 | −0,34 | 0,382 | 0,036 | 0,15 |
| Figuras de tensión | 40,0 % | 48,3 % | −8,3 pp | −0,14 | 0,458 | 0,42 | 1,0 |
| Figuras de alineación | 57,5 % | 72,5 % | −15,0 pp | −0,24 | 0,425 | 0,17 | 0,68 |

T en percentil medio 52,5 frente a 29,7 (p = 0,0001 sin corregir, como
en era es variable secundaria). Logística con SSN: T coef. +1,25
(p = 0,007); C cambia de signo otra vez (+0,43, p = 0,35), coherencia
no confirmada tampoco fuera de muestra. Sensibilidad T ventana ±15
días p = 0,0087; figuras de tensión orbes ±4°/±10° nulas o negativas:
no es el orbe.

Secundarios: solo GST (n = 25), T d = +0,55, p Bonf. 0,048, figuras
nulas; solo FLR X (n = 16), T nula (p = 0,42) y figuras de tensión
menos frecuentes (−20,8 pp). La señal de T fuera de muestra la cargan
las tormentas, al revés que en entrenamiento, donde la cargaban las
fulguraciones: inestabilidad entre catálogos, escrita en grande.

## Diagnóstico (declarado en el preregistro)

- **Núcleo de marea otra vez nulo:** T_nucleo4 d = +0,06, p = 0,72;
  FTRT-V p = 0,73. Como en era, la señal de T viene de los interiores
  rápidos, no del núcleo Venus-Tierra-Júpiter-Saturno: posible alias
  anual/estacional no controlado del todo (la logística marca sin_mes
  p = 0,001, ojo).
- **Desfile ahora al revés:** 45,0 % en eventos frente a 70,0 % en
  controles (p = 0,0041 sin corregir). En entrenamiento subía; fuera
  de muestra baja, que es lo que H2 predecía. Las familias de figuras
  no se comportan de forma estable entre eras.
- Recuentos crudos: n_T_cuadratura y n_gran_cruz salen positivos
  (d ≈ +0,27) aunque la presencia binaria de figura salga negativa:
  con n = 40 eso es ruido hasta demostrar lo contrario, no rescate.
- Potencia: n = 40 < 60, como se advirtió en el preregistro. El fallo
  de (b) es de signo contrario, no solo de p grande, pero el intervalo
  es ancho.

## Veredicto según criterios preregistrados

- (a) T signo correcto, p Bonf. 0,028 < 0,05: **pasa**.
- (b) Figuras de tensión más frecuentes: **falla** (40,0 % frente a
  48,3 %).
- (c) T sobrevive a SSN como covariable (p = 0,007): **pasa**.

Según lo escrito antes de mirar, la hipótesis en esta forma **cae fuera
de muestra**: la figura discreta (T cuadratura / gran cruz con orbe
±8°) no distingue evento de control en datos nuevos. Lo que queda en
pie, como pista afinada y no como descubrimiento, es la tensión
continua T con efecto d ≈ +0,46 fuera de muestra y +0,23 en
entrenamiento, cargada por interiores rápidos y con alias estacional
por descartar.

Siguiente afinación propuesta, sin ejecutarla sin aprobación: o
reformular la hipótesis solo sobre T continua con control estacional
duro (controles mismo mes exacto y diagnóstico por planeta interior),
preregistrada de nuevo; o cambiar de observable a fase del ciclo
Schwabe (sincronización tipo Stefani), que era la salida preregistrada
si caía. Crear para refutar: la figura cayó, la tensión sigue en pie
bajo sospecha, y ambas cosas quedan escritas.
