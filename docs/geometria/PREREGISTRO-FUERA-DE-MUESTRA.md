# Preregistro prueba fuera de muestra — detector de geometría FTRT

Escrito el 24-12-2026, con el «Sí, si crees que es necesario» de
Benjamín, **antes** de descargar ningún dato posterior a 2024. Es la
prueba dura preregistrada en `CONTRASTE-ERA.md`: la hipótesis se sostuvo
formalmente en 2010-2024 (T p Bonf. 0,0058; figuras de tensión 56,7 %
frente a 43,2 %, p Bonf. 0,0040; AUC 0,58) con límites serios (desfile
también sube, núcleo Venus-Tierra-Júpiter-Saturno nulo, señal en
interiores rápidos con posible alias anual, efecto mayor 2020-2024).
Fuera de muestra decide: si cae, cae.

## Diseño fijado (idéntico al de era, sin mover postes)

1. **Catálogo primario:** días de evento = unión de GST con Kp máximo
   ≥ 5 y fulguraciones FLR clase X, **2025-01-01 a 2026-12-24**, DONKI
   vía servicio directo CCMC (misma fuente y desviación técnica ya
   declarada que en el contraste DONKI; DEMO_KEY no hace falta). Si la
   descarga limita el rango, se declara el rango real obtenido.
2. **Controles caso-cruce misma era:** 3 por evento, sin evento primario
   en ±15 días, distancia temporal 30-365 días, mismo mes calendario
   ±1, azar con semilla 20261224, sin reutilizar si el pool basta.
   Pool de candidatos restringido al mismo periodo fuera de muestra
   (2025-01-01 a 2026-12-24) para no mezclar con la muestra de
   entrenamiento. Se declara cuántos eventos quedan sin control.
3. **Definiciones sin tocar:** aspectos ±6°, figuras ±8°, 8 planetas,
   ventana ±3 días primaria, `T = Σ sin(Δλ)·sqrt(mu_i·mu_j)`,
   coherencia C, figuras de tensión (T cuadratura o gran cruz) y de
   alineación (desfile o gran trígono). Efemérides JPL DE440s, 12:00 UTC.
4. **Contraste:** diferencia emparejada evento − media de sus 3
   controles; permutación de signos 20.000, semilla fija; familia
   primaria de 4 variables (T, C, fig. tensión, fig. alineación),
   Bonferroni ×4; AUC reportado.
5. **Covariable de fase:** logística con T, C, fig_tensión
   estandarizadas + SSN suavizado SILSO V2.0 interpolado al día +
   sin/cos de mes, como en era. Si el SSN suavizado no cubre los
   últimos meses (retraso de publicación), se declara la cobertura real
   y se usa el último valor disponible arrastrado (ffill), sin inventar.
6. **Diagnósticos declarados:** T_nucleo4 (Venus-Tierra-Júpiter-Saturno),
   FTRT-V, desfile solo, sensibilidades ventana ±15 días y orbes
   ±4°/±10° para figuras de tensión, secundarios solo GST / solo FLR X.
   Alias anual/interiores: si T total sale y T_nucleo4 no, se dice tal
   cual, como en era.

## Hipótesis y criterios (los mismos de era)

Signo esperado: T ↑, C ↓, figuras de tensión más frecuentes, figuras
de alineación no más frecuentes en eventos.

- **La pista sobrevive fuera de muestra** solo si (a) T signo correcto
  y p Bonferroni < 0,05, **y** (b) figuras de tensión más frecuentes,
  **y** (c) el coeficiente de T en la logística con SSN mantiene signo
  y p < 0,05.
- **Cae** si falla cualquiera de (a), (b) o (c). En ese caso se escribe
  «refutada fuera de muestra» sin maquillar y se propone el observable
  de fase del ciclo (sincronización tipo Stefani), sin ejecutarlo sin
  aprobación.
- **Potencia declarada de antemano:** el periodo fuera de muestra es
  ~2 años frente a 15 de entrenamiento; si el número de eventos con
  control es pequeño (< 60), un resultado nulo puede ser falta de
  potencia y no refutación limpia: se reportará el tamaño de efecto d
  y su intervalo para distinguir «efecto ausente» de «no se ve». El
  criterio formal, aun así, es el de arriba, sin moverlo después.
