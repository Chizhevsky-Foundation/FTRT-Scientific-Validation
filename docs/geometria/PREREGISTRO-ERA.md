# Preregistro afinación era — detector de geometría FTRT

Escrito la noche del 23-12-2026, con el «Claro que sí 👍» de Benjamín,
**antes** de calcular ningún resultado nuevo. Tras el contraste DONKI
refutado (`CONTRASTE-DONKI.md`: tensión T artefacto de emparejamiento
entre ciclos + catálogo no homogéneo; figuras de tensión refutadas).

## Diseño fijado

1. **Catálogo homogéneo primario:** días de evento = unión de GST con
   Kp máximo ≥ 5 y fulguraciones FLR clase X, 2010-2024, desde la caché
   DONKI ya descargada (`data/geometria/eventos_donki.csv`). CME ≥ 1000 km/s fuera del
   primario por inhomogeneidad; análisis separado declarado como
   secundario, mismo diseño.
2. **Controles caso-cruce misma era:** para cada día de evento, 3
   controles sin evento primario en ±15 días, a distancia temporal
   entre 30 y 365 días del evento (ventana ±1 año, excluyendo el mes
   del evento para no contaminar con la misma región activa), mismo
   mes calendario ±1 mes (estación), elegidos al azar con semilla
   20261223, sin reutilizar controles si el pool basta. Se declara la
   distribución de distancias temporales resultante.
3. **Definiciones sin tocar:** aspectos ±6°, figuras ±8°, 8 planetas,
   ventana ±3 días primaria, `T = Σ sin(Δλ)·sqrt(mu_i·mu_j)`,
   coherencia C, figuras de tensión (T cuadratura o gran cruz) y de
   alineación (desfile o gran trígono). Efemérides JPL DE440s, 12:00 UTC.
4. **Contraste:** diferencia emparejada evento − media de sus 3
   controles; permutación de signos 20.000 dentro de cada estrato
   evento (sign-flip), semilla fija. Familia primaria de 4 variables
   (T, C, fig. tensión, fig. alineación), Bonferroni ×4.
5. **Covariable de fase:** regresión logística condicional por estratos
   (o logística con SSN) — se fija: logística con T, C, fig_tensión
   estandarizadas + SSN suavizado SILSO (media mensual suavizada V2.0,
   interpolado al día) + sin/cos de mes. La fase entra como covariable,
   no como emparejamiento entre ciclos.
6. **Sensibilidades declaradas:** ventana ±15 días para T y C; orbes
   ±4°/±10° para figuras de tensión; catálogo CME separado; solo GST;
   solo FLR X.

## Hipótesis y criterios de refutación

Signo esperado (el mismo de la propuesta): T ↑, C ↓, figuras de tensión
más frecuentes, figuras de alineación no más frecuentes en eventos.

- **Se sostiene** solo si T tiene signo correcto y p Bonferroni < 0,05
  **y** el coeficiente de T en la logística con SSN mantiene signo y
  p < 0,05.
- **Refutada en esta forma** si (a) T p Bonf. > 0,05 o signo contrario;
  o (b) figuras de tensión no más frecuentes; o (c) el efecto de T
  desaparece con SSN como covariable.
- Si nada sobrevive: se propone cambio de observable a fase del ciclo
  Schwabe como respuesta (sincronización tipo Stefani), sin ejecutarlo
  sin aprobación. Si algo sobrevive limpio: se propone fuera de muestra
  post-2024, sin ejecutarlo sin aprobación.
