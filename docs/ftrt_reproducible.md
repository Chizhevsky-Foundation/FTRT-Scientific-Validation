# FTRT reproducible

Definición cerrada y verificable del índice FTRT, construida el 23-12-2026
tras comprobar que los valores registrados en `data/ftrt_results.csv` no
eran reproducibles desde el código del repositorio. Crear para aprender y
refutar teorías: una idea casi nunca sale a la primera; necesita trabajo y
afinación.

## Definición

Efemérides JPL DE440s vía skyfield (la misma familia que sirve JPL
Horizons; comprobación cruzada: Júpiter el 2024-05-10 a 5,0136 UA según
Horizons, 5,014 UA según DE440s). Posiciones heliocéntricas a las 12:00 UTC
del día del evento. Para cada planeta *i*:

```text
mu_i = (M_i / M_J) / (d_i / UA)^3        n_i = unitario Sol→planeta

FTRT-E (escalar)   = Σ mu_i
FTRT-V (vectorial) = | Σ mu_i · n_i |
FTRT-T (tensorial) = || Σ mu_i · (3 n_i n_iᵀ − I) ||_F / √6
Coherencia C       = FTRT-T / FTRT-E ∈ [0,1]
```

Normalización por `mu_ref = Σ (M_i/M_J)/(a_i/UA)^3` (semiejes mayores), de
modo que FTRT-E ≈ 1 en condiciones típicas.

Planetas: los 8 (`todos8`) como conjunto primario. Mercurio entra porque su
marea media es ~43 % de la de Venus; excluirlo era un error silencioso.
Marte entra por completitud. La Luna no entra como cuerpo aparte: la Tierra
se toma como baricentro Tierra–Luna con la masa del sistema. Sensibilidades
declaradas: `nucleo4`, `repo6` y `v-e-j` (Venus–Tierra–Júpiter).

## Uso

```bash
pip install skyfield numpy scipy
python src/ftrt_reproducible.py
```

Descarga `de440s.bsp` (~32 MB) la primera vez. Lee el dataset registrado
archivado en `data/historia/` y regenera
`data/eventos_ftrt_reproducible.csv` y
`results/resultados_ftrt_reproducible.json`. Semilla fija 20261223.

## Resultados honestos (16 eventos)

Ninguna definición reproducible sostiene la señal positiva del índice
registrado:

- FTRT-E (escalar, la intención original): sin correlación con
  log₁₀(magnitud), r = −0,13, p permutación = 0,64.
- FTRT-V (vectorial): signo negativo, r = −0,55, p = 0,027. Los eventos
  mayores caen cuando la suma direccional se cancela.
- FTRT-T y coherencia C: también negativos, no significativos tras
  corrección por comparaciones múltiples (21 variables; con Bonferroni
  ninguna definición reproducible es significativa).
- Distancia Sol–baricentro real: r = +0,49, p = 0,055, sugerente, no
  probada.
- El r = 0,64 del índice registrado frente a magnitud (r = 0,79 frente a
  log-magnitud) era correlación del dataset simulado estimado a mano, no de
  la marea real. Ver `data/historia/README.md`.

Los umbrales de alerta anteriores (2,5 «crítico», 4,0 «extremo») pertenecen
al índice registrado y no se heredan: en la escala física FTRT-E varía entre
0,88 y 1,21. Si se adoptan umbrales nuevos, deben reconstruirse desde la
distribución (percentiles).

Siguiente afinación: eventos NASA DONKI con días de control emparejados por
fase del ciclo de Schwabe, hipótesis preregistrada antes de mirar.
