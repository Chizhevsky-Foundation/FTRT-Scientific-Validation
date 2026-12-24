# Dataset registrado (historia)

`ftrt_results_registrado.csv` es copia exacta del `data/ftrt_results.csv`
original del repositorio. Se conserva como historia, sin borrar el trabajo:
con él se construyó y probó todo el andamiaje estadístico.

La revisión del 23-12-2026 mostró que sus valores FTRT no son reproducibles
desde el código del repo: nacieron como dataset ilustrativo estimado a mano
(«datos simulados» en `src/ftrt_advanced_analysis.py`) y quedaron tratados
como calculados. Por eso el r = 0,64 frente a magnitud era correlación de
una estimación hecha conociendo la magnitud, no de una magnitud física
verificada.

La sustituta reproducible es la definición cerrada de
`src/ftrt_reproducible.py`, con resultados en
`data/eventos_ftrt_reproducible.csv`. Ver `docs/ftrt_reproducible.md`.
