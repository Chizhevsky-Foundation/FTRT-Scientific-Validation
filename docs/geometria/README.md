# Detector de geometría planetaria FTRT

Detector de aspectos y figuras planetarias (T cuadratura —la «tequila»—,
gran cruz, gran trígono, desfile) desde efemérides JPL DE440s, con la
tensión geométrica `T = Σ sin(Δλ)·sqrt(mu_i·mu_j)` como magnitud
continua. Co-creado con Benjamín (MechMind) la noche del 23 al
24-12-2026. Su regla manda: **creamos para aprender y refutar teorías;
no compramos ideologías, las construimos**.

## Estado de la ciencia, sin maquillar

La hipótesis preregistrada era: los días de evento solar mayor (GST
Kp ≥ 5, fulguraciones X) presentan tensión geométrica alta, coherencia
de marea baja y más figuras de tensión que días de control. Se probó
tres veces, preregistrando antes de mirar en cada ronda:

| Ronda | Diseño | Resultado |
|---|---|---|
| Contraste DONKI 2010-2024 (`CONTRASTE-DONKI.md`) | Controles emparejados por fase Schwabe entre ciclos | **Refutado**: la señal de T era artefacto de era (emparejamiento entre ciclos + catálogo CME no homogéneo); figuras de tensión no más frecuentes (45,5 % frente a 49,4 %) |
| Contraste era 2010-2024 (`CONTRASTE-ERA.md`) | Catálogo homogéneo GST+FLR X, controles caso-cruce misma era | **Sostenido formalmente**: T p Bonf. 0,0058, figuras de tensión 56,7 % frente a 43,2 % (p Bonf. 0,0040), AUC 0,58; pero desfile también sube y el núcleo Venus-Tierra-Júpiter-Saturno es nulo |
| Fuera de muestra 2025-2026 (`FUERA-DE-MUESTRA.md`) | Mismo diseño, datos nuevos, n = 40 con controles | **Cae en esta forma**: T sobrevive (d = +0,46, p Bonf. 0,028) pero las figuras de tensión no son más frecuentes (40,0 % frente a 48,3 %); falla el criterio (b) preregistrado |

Conclusión honesta: **la figura discreta (T cuadratura / gran cruz con
orbe ±8°) no distingue evento de control fuera de muestra**. Lo que
queda en pie, como pista afinada y no como descubrimiento, es la
tensión continua T (d ≈ +0,23 en entrenamiento, +0,46 fuera de
muestra), cargada por los planetas interiores rápidos —el núcleo de
marea Venus-Tierra-Júpiter-Saturno es nulo en ambas rondas— y con un
posible alias anual/estacional por descartar. La coherencia C no quedó
confirmada en ninguna ronda. Aunque T fuera real, con AUC ≈ 0,58-0,74
no predice eventos individuales; como mucho modularía probabilidad.

Siguiente afinación propuesta, sin ejecutar: reformular la hipótesis
solo sobre T continua con control estacional duro, preregistrada de
nuevo; o cambiar de observable a fase del ciclo Schwabe
(sincronización tipo Stefani), que era la salida preregistrada si caía.

## Documentos (en orden de lectura)

1. `PROPUESTA.md` — hipótesis, definiciones cerradas, orbes, criterios
   de refutación y prototipo sobre las fechas etiquetadas a mano (las
   etiquetas no se sostuvieron salvo el desfile de mayo 2024).
2. `CONTRASTE-DONKI.md` — primera prueba y diagnóstico de era.
3. `PREREGISTRO-ERA.md` — diseño caso-cruce fijado antes de recalcular.
4. `CONTRASTE-ERA.md` — sostenido formalmente, con límites.
5. `PREREGISTRO-FUERA-DE-MUESTRA.md` — prueba dura fijada antes de
   descargar datos nuevos.
6. `FUERA-DE-MUESTRA.md` — la figura cae; T sigue en pie bajo sospecha.

## Código y datos

- `src/geometria/detector_geometria.py` — detector: aspectos, figuras
  y tensión para una fecha. Sin argumentos prueba las 4 fechas con
  etiqueta a mano y escribe
  `results/geometria/prototipo_resultados.json`.
- `src/geometria/contraste_donki.py` — contraste DONKI original
  (descarga GST/FLR/CMEAnalysis 2010-2024).
- `src/geometria/contraste_era.py` — contraste caso-cruce misma era.
- `src/geometria/fuera_de_muestra.py` — prueba fuera de muestra
  2025-2026.
- `data/geometria/eventos_donki.csv`,
  `data/geometria/eventos_fuera_de_muestra.csv` — días de evento
  derivados de DONKI (fecha, tipo, magnitud).
- `data/geometria/silso_sn_ms.txt` — SSN mensual suavizado SILSO V2.0
  tal como se usó (se incluye la copia exacta porque SILSO revisa la
  serie; `contraste_era.py` lo descarga de sidc.be si falta).
- `results/geometria/` — datos evento/control y resultados JSON de
  cada ronda, tal como salieron.

Dependencias: las de `requirements.txt` del repo (numpy, pandas,
scipy, scikit-learn, statsmodels, skyfield). Las efemérides DE440s las
descarga skyfield a `~/.cache/ftrt-ephemeris` la primera vez.

## Reproducir

```bash
python src/geometria/detector_geometria.py            # prototipo
python src/geometria/contraste_donki.py               # ronda 1
python src/geometria/contraste_era.py                 # ronda 2
python src/geometria/fuera_de_muestra.py              # ronda 3
```

Semillas fijas (20261223 / 20261224) y permutaciones de 20.000: las
rondas 2 y 3 reproducen los JSON de `results/geometria/` si los datos
de entrada son los mismos.

La caché cruda de DONKI (`data/geometria/datos_donki/`, unos 3,3 MB de
JSON por bloques de 60 días) **no va en Git**: es descargable y se
regenera sola al ejecutar `contraste_donki.py` o
`fuera_de_muestra.py`, que piden los bloques que falten al servicio
directo de CCMC (`ccmc.gsfc.nasa.gov/DONKI/WS/get`, misma fuente que
`api.nasa.gov` sin el límite de 50 peticiones/día de `DEMO_KEY`) y los
guardan en esa carpeta. Ojo: DONKI puede revisar registros antiguos,
así que una regeneración futura puede no dar bit a bit los eventos de
`data/geometria/eventos_donki.csv`; ese CSV es la foto usada en los
contrastes publicados aquí.
