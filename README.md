# FTRT — Validación científica

Fuerzas de Marea Relativas Totales (FTRT): ¿se relacionan las
configuraciones planetarias, medidas como marea gravitatoria sobre el Sol,
con las grandes tormentas solares? Este repositorio contrasta esa hipótesis
con una definición cerrada y reproducible. Crear para aprender y refutar
teorías: una idea casi nunca sale a la primera; necesita trabajo y
afinación.

## Estado real (diciembre de 2026)

La definición vigente es el **FTRT reproducible** de
[`docs/ftrt_reproducible.md`](docs/ftrt_reproducible.md), incorporada en el
PR #2. Sustituye al índice anterior del repositorio, cuyos valores no eran
reproducibles desde el código: procedían de un dataset simulado estimado a
mano (ver [`data/historia/README.md`](data/historia/README.md), donde ese
dataset se conserva como historia).

Consecuencias, sin maquillar:

- La correlación positiva que se anunciaba antes (r = 0,64 frente a
  magnitud; r = 0,79 frente a log-magnitud) era del dataset simulado, no de
  la marea real. **No debe citarse como resultado.**
- Los antiguos niveles de alerta (NORMAL < 1,5, CRÍTICO > 2,5, EXTREMO >
  4,0) pertenecían a ese índice registrado y **no se heredan**: en la escala
  física el FTRT escalar varía entre 0,88 y 1,21. Hoy este proyecto **no
  tiene niveles de alerta válidos** y no debe usarse para alertar de nada.
  Si algún día se adoptan umbrales, habrá que reconstruirlos desde la
  distribución (p. ej. percentiles), no heredarlos.
- Documentos y páginas anteriores a la definición reproducible (parte de
  `docs/`, los notebooks exploratorios y el código histórico de `src/`)
  pueden seguir mencionando la fórmula y los umbrales antiguos. La fuente
  vigente es `docs/ftrt_reproducible.md`; el resto es andamiaje e historia
  reutilizables, no la definición actual.

## Qué es el FTRT reproducible

Efemérides JPL DE440s vía [skyfield](https://rhodesmill.org/skyfield/) (la
misma familia de efemérides que sirve JPL Horizons), posiciones
heliocéntricas a las 12:00 UTC del día del evento. Para cada planeta *i*:

```text
mu_i = (M_i / M_J) / (d_i / UA)^3        n_i = unitario Sol→planeta

FTRT-E (escalar)   = Σ mu_i
FTRT-V (vectorial) = | Σ mu_i · n_i |
FTRT-T (tensorial) = || Σ mu_i · (3 n_i n_iᵀ − I) ||_F / √6
Coherencia C       = FTRT-T / FTRT-E ∈ [0, 1]
```

Normalización por `mu_ref = Σ (M_i/M_J)/(a_i/UA)^3` (semiejes mayores), de
modo que FTRT-E ≈ 1 en condiciones típicas. Conjunto primario: los 8
planetas (`todos8`). Mercurio entra porque su marea media es ~43 % de la de
Venus; excluirlo «por masa insignificante» era un error silencioso. La Luna
no entra como cuerpo aparte: la Tierra se toma como baricentro Tierra–Luna
con la masa del sistema. Sensibilidades declaradas: `nucleo4`, `repo6` y
`v-e-j` (Venus–Tierra–Júpiter).

## Resultados honestos (16 eventos)

Ninguna definición reproducible sostiene la señal positiva del índice
registrado. Contraste frente a log₁₀(magnitud), n = 16:

| Variable | r de Pearson | p (permutación) | Lectura |
|---|---|---|---|
| FTRT-E (escalar, intención original) | −0,13 | 0,64 | Sin correlación |
| FTRT-V (vectorial) | −0,55 | 0,027 | Signo contrario: los eventos mayores caen cuando la suma direccional se cancela |
| FTRT-T (tensorial) | −0,42 | 0,11 | Negativo, no significativo |
| Coherencia C | −0,45 | 0,080 | Negativa, no significativa |
| Distancia Sol–baricentro real | +0,49 | 0,055 | Sugerente, no probada |

Cautela obligada: se contrastaron 21 variables; con corrección de
Bonferroni (p < 0,0024) **ninguna** definición reproducible es
significativa. La señal negativa de FTRT-V es una pista para preregistrar,
no un descubrimiento.

Siguiente afinación prevista: eventos de clima espacial de NASA DONKI con
días de control emparejados por fase del ciclo de Schwabe, con la hipótesis
preregistrada antes de mirar (signo negativo para FTRT-V/C, positivo para
la distancia al baricentro). El detector de geometría asociado a esa línea
es trabajo en curso y **todavía no forma parte de `main`**; si entra, lo
hará en su propio PR, con su preregistro y sus resultados.

## Cómo ejecutar

Requisitos: Python 3.8+ (ver `requirements.txt`). Para el cálculo
reproducible basta el mínimo:

```bash
pip install skyfield numpy scipy
python src/ftrt_reproducible.py
```

La primera vez descarga `de440s.bsp` (~32 MB) a `~/.cache/ftrt-ephemeris`.
Lee el dataset registrado archivado en `data/historia/` y regenera
`data/eventos_ftrt_reproducible.csv` y
`results/resultados_ftrt_reproducible.json`, con semilla fija 20261223.

Para el entorno completo (notebooks, estadística, visualización):

```bash
python -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Nota: `run_ftrt.py` es por ahora un stub que solo imprime `READY` y la
versión de Python; no es el punto de entrada del cálculo. El cálculo
vigente es `src/ftrt_reproducible.py`.

## Estructura

```text
.
├── src/
│   ├── ftrt_reproducible.py       # Cálculo vigente (DE440s, E/V/T/C)
│   ├── ftrt_calculator.py         # Código histórico, anterior a la definición reproducible
│   ├── ftrt_advanced_analysis.py  # Andamiaje estadístico histórico
│   └── utils.py                   # Utilidades históricas
├── data/
│   ├── eventos_ftrt_reproducible.csv  # 16 eventos, valores reproducibles
│   ├── historical_events.csv
│   ├── ftrt_results.csv           # Índice registrado (ver data/historia/)
│   └── historia/                  # Dataset registrado archivado como historia
├── results/
│   ├── resultados_ftrt_reproducible.json
│   └── …                          # Informes de la etapa anterior
├── notebooks/                     # Exploración (etapa anterior; ver nota de estado)
├── docs/
│   ├── ftrt_reproducible.md       # Definición y resultados vigentes
│   ├── methodology.md             # Documentación de la etapa anterior
│   ├── chizhevsky_legacy.md
│   ├── references.md
│   └── index.html                 # Página del proyecto (etapa anterior)
├── requirements.txt
├── run_ftrt.py                    # Stub: solo imprime READY
└── .github/dependabot.yml         # Actualizaciones agrupadas (pip y GitHub Actions)
```

## Contribuir

Ver [`CONTRIBUTING.md`](CONTRIBUTING.md). En particular: cualquier cambio
en la definición del índice o en el contraste debe venir con la hipótesis
declarada antes de mirar los datos y con resultados reproducibles desde el
código, salgan positivos, negativos o nulos. Los resultados que refutan
también se publican: eso es el trabajo.

## Referencias

- [`docs/ftrt_reproducible.md`](docs/ftrt_reproducible.md) — definición
  cerrada, uso y resultados.
- [`docs/references.md`](docs/references.md) — literatura y fuentes.
- [`docs/chizhevsky_legacy.md`](docs/chizhevsky_legacy.md) — el legado de
  Alexander Leonidovich Chizhevsky (1897–1964), a cuya memoria está
  dedicado este proyecto.

## Licencia

MIT. Ver [`LICENSE`](LICENSE).
