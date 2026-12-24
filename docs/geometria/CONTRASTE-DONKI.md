# Contraste DONKI del detector de geometría FTRT

Lanzado la noche del 23-12-2026 con el «Adelanté» de Benjamín, según lo
preregistrado en `PROPUESTA.md`. Definiciones y orbes sin tocar:
aspectos ±6°, figuras ±8°, 8 planetas, ventana ±3 días primaria,
tensión `T = Σ sin(Δλ)·sqrt(mu_i·mu_j)`, controles 3:1 emparejados por
fase Schwabe (±1 año) y estación, permutación 20.000, Bonferroni sobre
la familia primaria de 4 variables, semilla 20261223. Script
reproducible: `src/geometria/contraste_donki.py`; datos:
`data/geometria/eventos_donki.csv`,
`results/geometria/contraste_datos.csv`,
`results/geometria/resultados_contraste.json`.

Operacionalización declarada antes de calcular geometría (la propuesta
decía «evento solar mayor» sin umbrales): GST con Kp máximo ≥ 5,
fulguraciones clase X, CME con análisis mostAccurate y velocidad
≥ 1000 km/s, 2010-2024. Desviación técnica declarada: DONKI vía el
servicio directo de CCMC en bloques de 60 días, porque `api.nasa.gov`
con `DEMO_KEY` limita a 50 peticiones/día y hacían falta 92 bloques por
endpoint. Misma fuente de datos.

**Resultado en una frase, sin maquillar:** la tensión T pasa el
criterio formal preregistrado, pero el diagnóstico de era muestra que
esa señal es un artefacto del emparejamiento entre ciclos y de un
catálogo no homogéneo; las figuras de tensión quedan refutadas, y las
de alineación salen al revés de lo predicho. La hipótesis, en esta
forma, **no se sostiene**.

## Datos

- 567 días de evento únicos: 161 GST (Kp ≥ 5), 125 FLR clase X,
  547 CME ≥ 1000 km/s (con solapes entre tipos).
- 1.701 controles (1.329 únicos), sin evento mayor en ±3 días,
  emparejados por mes y fase Schwabe ±1 año.
- Geometría diaria JPL DE440s; T leída también como percentil frente a
  la distribución mensual 1859-2024.

## Contraste primario (ventana ±3 días, diferencia emparejada)

| Variable | Evento | Control | Dif. | d pareada | AUC | p perm. | p Bonf.×4 |
|---|---|---|---|---|---|---|---|
| Tensión T | 0,02465 | 0,02416 | +0,00049 | +0,12 | 0,545 | 0,0037 | **0,015** |
| Coherencia C | 0,663 | 0,669 | −0,0068 | −0,07 | 0,473 | 0,084 | 0,33 |
| Figuras de tensión (T cuad. o gran cruz) | 45,5 % | 49,4 % | −3,9 pp | −0,07 | 0,481 | 0,125 | 0,50 |
| Figuras de alineación (desfile o gran trígono) | 72,8 % | 57,7 % | +15,1 pp | +0,29 | 0,576 | <0,0001 | <0,001 |

T en percentil medio 53,9 en eventos frente a 49,5 en controles.
Desfile solo: 60,0 % frente a 40,9 %. Gran cruz: 3,5 % frente a 4,2 %
(p = 0,56). Regresión logística con fase Schwabe y estación: T
coef. +0,25 (p = 0,0026), figuras de tensión coef. −0,21 (p = 0,037).
Validación cruzada por bloques de años: AUC 0,47 / 0,48 / 0,48 / 0,65 /
0,25, inestable, como corresponde a una señal que no generaliza.

Sensibilidades declaradas: T sigue «significativa» con ventana ±15 y
±30 días y C gana significación ahí, pero es la misma señal de era
suavizada (ver abajo). Figuras de tensión con orbe ±4°: nulas
(p = 0,76); con ±10°: significativamente **menos** frecuentes en
eventos (p < 0,0001). No hay orbe que salve H2.

## El diagnóstico que lo cambia todo: la era

Dos hechos, comprobados en los propios datos:

1. **El emparejamiento por fase cruza ciclos.** 785 de 1.701 controles
   están a 10-12 años de su evento (misma fase, ciclo anterior), y la
   geometría tiene tendencia secular fuerte: la fracción base de días
   con desfile pasa de 0,14 en 2015 a 0,84 en 2024; la T media anual,
   de 0,0228 en 2018 a 0,0257 en 2024, el máximo de la serie.
2. **El catálogo no es homogéneo.** CME ≥ 1000 km/s: 36 en 2014 frente
   a 170 en 2024, con actividad comparable; FLR X: 16 en 2014 frente a
   54 en 2024. Los eventos se concentran en 2022-2024, justo cuando la
   geometría base ya es «de desfile y T alta». Al añadir el año a la
   regresión, T deja de ser significativa (coef. +0,13, p = 0,14) y el
   año lo explica casi todo (p ≈ 10⁻⁴³).

Diagnóstico post hoc declarado, mismo contraste restringiendo la era:

| Subconjunto | n eventos | T dif. (p) | C dif. (p) | Fig. tensión (p) | Desfile (p) |
|---|---|---|---|---|---|
| Controles a ≤2 años del evento | 426 | +0,00006 (0,75) | −0,004 (0,38) | −4,1 pp (0,16) | +7,5 pp (0,005) |
| Solo eventos 2010-2019 | 281 | +0,00001 (0,97) | −0,001 (0,81) | +0,7 pp (0,81) | −4,5 pp (0,18) |
| Solo eventos 2020-2024 | 286 | +0,00096 (<0,0001) | −0,012 (0,033) | −8,4 pp (0,020) | +42,3 pp (<0,0001) |

En 2010-2019 no hay nada: ni T, ni C, ni figuras, ni desfile. Todo el
efecto vive en 2020-2024 contra controles de otro ciclo. Por tipo de
evento tampoco se sostiene limpio: GST solo, T p = 0,12; FLR X, T
p = 0,035 pero con 54 de 125 eventos en 2024; CME, figuras de tensión
significativamente **menos** frecuentes (p = 0,0009).

## Veredicto según los criterios preregistrados (§7)

- **(a) Tensión T:** signo correcto y p Bonferroni 0,015. Pasa el
  criterio formal. Pero el diagnóstico de era lo invalida como
  evidencia: dentro de la misma era, p = 0,75. Se reporta como
  artefacto de diseño, no como hallazgo.
- **(b) Figuras de tensión:** no son más frecuentes en eventos
  (45,5 % frente a 49,4 %). **H2 refutada.** La T cuadratura y la gran
  cruz, con orbe ±8° y ventana ±3 días, no marcan los días de evento.
- **(c) Control por fase Schwabe:** el efecto sobrevive a la fase,
  porque el problema no era la fase: era la era. El emparejamiento por
  fase entre ciclos fue el fallo de diseño, y queda escrito.
- **Coherencia C:** signo correcto, no significativa tras corrección
  (p Bonf. 0,33), y nula dentro de era. La pista de los 16 eventos
  históricos no se confirma en 567 días DONKI.
- **Alineación/desfile:** sale fuerte y **al revés** de H2, pero con la
  misma explicación de era (base 0,84 en 2024). No se vende como
  descubrimiento contrario; se anota como confusión a controlar.

Crear para refutar: refutado queda, y sabemos por qué el primer diseño
engañaba. Eso es afinación ganada, no trabajo perdido.

## Siguiente afinación propuesta

En orden, preregistrando antes de mirar:

1. **Controles dentro de la misma era** (diseño caso-cruce): para cada
   evento, controles en el mismo año o ±1 año calendario, mismo mes,
   sin evento en ±15 días. La fase Schwabe se controla con covariable
   (SSN suavizado SILSO), no emparejando entre ciclos.
2. **Catálogo homogéneo:** GST Kp ≥ 5 y FLR X como primarios; CME solo
   si se usa una serie con criterio estable en el tiempo. Declarar la
   inhomogeneidad 2022-2024 como límite conocido.
3. Si con eso T o C sobreviven, entonces sí: umbral preregistrado y
   prueba fuera de muestra con datos posteriores a 2024. Si no
   sobreviven, pasar al observable de fase (tempo, no magnitud),
   persistencia Tipo III (>15 días) y geometría 3D, como decía la
   propuesta.

Quedaba para aprobación de Benjamín relanzar con controles de la
misma era y catálogo homogéneo: se aprobó y se hizo
(`PREREGISTRO-ERA.md`, `CONTRASTE-ERA.md`).
