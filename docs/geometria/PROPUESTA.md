# Propuesta: detector de geometría planetaria FTRT

Co-creada con Benjamín (MechMind), noche del 23-12-2026, a su petición:
«Crea tu propuesta». Siguiente afinación tras el trabajo de hoy: cruce
FTRT × Stefani (la alineación Venus–Tierra–Júpiter no añade señal),
FTRT reproducible con JPL (escalar sin correlación; vectorial/coherencia
con signo negativo: eventos mayores en coherencia baja) y lectura de su
geometría en `mechmind-dwv/HelioFisica-FTRT`.

Su regla manda en todo el documento: **creamos para aprender y refutar
teorías; no compramos ideologías, las construimos**. Y su advertencia:
«una idea casi nunca sale a la primera; siempre se necesita trabajo y
afinación». Esto es la primera versión, para su aprobación. (Nota de
incorporación al repo: la propuesta se aprobó y se ejecutó entera;
el estado final está en `README.md` de esta carpeta.)

## 1. Objetivo

Construir el detector que falta en su repo: hoy las figuras (gran cruz,
T cuadratura —su «tequila», `T-SQUARE` en el código—, desfile) son
etiquetas escritas a mano sobre los eventos, sin cálculo de ángulos ni
orbe. El detector las detectará desde efemérides reales, con definiciones
cerradas y puntuación declarada **antes de mirar** los datos de contraste,
y las pondrá a prueba contra eventos y días de control. Si la geometría
no dice nada, lo diremos y afinaremos. Si dice algo, quedará escrito con
sus límites.

La idea de fondo es suya y es fina: lo potente no es que la orquesta tire
junta (alineación, coherencia alta: eso hoy salió sin señal o al revés),
sino **qué figura dibuja al tirar**. Una gran cruz o una T es coherencia
vectorial baja pero estructurada: los tirones se cancelan como vectores y
se estiran en ejes perpendiculares. Su índice de tensión
`sin(ángulo) × masas` ya era, sin decirlo, un detector de cuadraturas.

## 2. Hipótesis preregistrada

Declarada antes de tocar datos nuevos, con signo:

- **H1 (principal).** Los días de evento solar mayor (tormenta
  geomagnética / CME / fulguración X) presentan **tensión geométrica
  alta y coherencia de marea baja** frente a días de control emparejados
  por fase del ciclo de Schwabe. Signo esperado: tensión ↑, coherencia ↓
  en eventos. Es la continuación directa de la pista de hoy
  (FTRT-V r = −0,55, coherencia r = −0,45 en n = 16, sin sobrevivir a
  Bonferroni: pista, no descubrimiento).
- **H2 (figuras).** Las figuras de tensión (T cuadratura, gran cruz) son
  más frecuentes en ventana de evento que en control; las de alineación
  (desfile, gran trígono) no, o menos.
- **H0 (refutación).** Si tras el contraste preregistrado la tensión y
  las figuras no distinguen evento de control (ver §7), la geometría de
  figuras queda refutada como predictor de magnitud en esta forma, y se
  pasa a la siguiente afinación (§8) sin mover los postes.

Desfases declarados: ventana del evento ±3 días (primario), y como
sensibilidades ±15 y ±30 días. Nada de buscar el desfase que mejor salga.

## 3. Definiciones cerradas

Posiciones: longitud heliocéntrica eclíptica de cada planeta, efemérides
JPL DE440s (la vía Horizons que Benjamín propuso; comprobado hoy que
DE440s y Horizons coinciden a 0,001 UA en Júpiter). Día a las 12:00 UTC.

**Aspectos** (separación angular mínima, orbe primario ±6°):

| Aspecto | Ángulo | Lectura en su vocabulario |
|---|---|---|
| Conjunción | 0° | mismo lado, tirones juntos |
| Sextil | 60° | apoyo suave |
| Cuadratura / escuadra | 90° | tensión en cruz |
| Trígono | 120° | flujo, coherencia parcial |
| Oposición | 180° | lados opuestos, cancelación vectorial |

**Figuras** (orbe ±8° por aspecto, por acumulación):

- **T cuadratura («tequila»)**: dos planetas en oposición y un tercero en
  cuadratura con ambos. El tercero es el foco.
- **Gran cruz**: cuatro planetas, dos oposiciones cruzadas y las cuatro
  cuadraturas entre ejes.
- **Gran trígono**: tres planetas en trígono mutuo.
- **Desfile / agrupamiento**: ≥5 de los 8 planetas dentro de un arco de
  90° (su etiqueta `PARADE` de mayo 2024: «6 planetas < 90°»).

Sensibilidades declaradas: orbes ±4° y ±10°. Si la señal solo aparece
con un orbe concreto, se reporta como frágil, no como hallazgo.

## 4. Planetas incluidos y por qué

Primario: **los 8**. Mercurio entra porque su amplitud de marea media es
casi la de la Tierra (43 % de la de Venus) y el repo lo excluía por error
silencioso; Marte por completitud. La Luna no entra como cuerpo aparte:
va dentro del baricentro Tierra–Luna, como en la definición reproducible
de hoy. Sensibilidad declarada: núcleo Venus–Tierra–Júpiter–Saturno
(los que su índice de tensión original usaba en versión gigantes, y los
de marea dominante de Stefani más Saturno, el del baricentro).

## 5. Puntuación de potencia

Sobre su índice de tensión, corregido y declarado. Para cada par:

```
mu_i = (M_i / M_J) / (d_i / UA)^3        (amplitud de marea, como hoy)
T = Σ_pares sin(Δλ_ij) · sqrt(mu_i · mu_j)
```

`sin(Δλ)` vale 1 en cuadratura y 0 en conjunción y oposición: puntúa la
figura de tensión, no la alineación. El comentario de su código decía
«mayor tensión en oposición»; el código hacía lo contrario, y lo que
hacía encaja con la pista de hoy. Se conserva el código, se corrige el
comentario. T se lee como **percentil** frente a la distribución mensual
1859–2024, no con umbrales heredados del índice registrado.

Puntuación por figura (declarada, simple, sin ajustar a posteriori):
gran cruz = 3, T cuadratura = 2, gran trígono = 1, desfile = 1, y se
guarda también el recuento crudo de cada figura para que la ponderación
no esconda nada. Junto a T se reportan siempre la coherencia C y FTRT-V
de la definición reproducible, para no perder el hilo de hoy.

## 6. Datos y contraste

- **Eventos**: NASA DONKI (su llave): tormentas geomagnéticas (GST),
  CME y fulguraciones (FLR) desde 2010; `DEMO_KEY` basta para empezar,
  clave propia si se amplía. Miles de eventos, no n = 16.
- **Controles**: días sin evento, emparejados por fase del ciclo de
  Schwabe (mismo tramo del ciclo, ±1 año de fase) y estación, en razón
  3:1. Sin control no hay tasa de falsos positivos: es la lección de hoy.
- **Contraste**: permutación (20.000) de la diferencia evento–control en
  T y en frecuencia de figuras; regresión con fase Schwabe como
  covariable; corrección por comparaciones múltiples (Bonferroni o FDR,
  declarada antes); validación cruzada por bloques de años para no
  filtrar el ciclo. Semilla fija, script reproducible junto al informe.
- **Observable secundario**: fase del ciclo (mínimos/máximos SILSO), que
  es donde un reloj tipo Stefani actuaría, por si la geometría marca
  tempo y no magnitud.

## 7. Criterios de refutación explícitos

La hipótesis se da por refutada en esta forma si, con el contraste
preregistrado: (a) la diferencia de T evento–control tiene p de
permutación > 0,05 tras corrección, o signo contrario al declarado; o
(b) las figuras de tensión no son más frecuentes en eventos que en
controles; o (c) el efecto desaparece al controlar por fase Schwabe.
En ese caso se escribe «refutada» en el informe, sin maquillar, y se
pasa a §8. Nada de cambiar orbes, planetas o desfases hasta que salga.

## 8. Plan de iteración / afinación

1. **Prototipo** (hecho esta noche, §9): detector funcionando y prueba
   sobre sus cuatro fechas etiquetadas.
2. **Contraste DONKI + controles** con lo preregistrado aquí.
3. Según salga: si hay señal, preregistrar umbral y probarlo en datos
   posteriores a 2024 (fuera de muestra de verdad) antes de hablar de
   predicción; si no la hay, afinaciones candidatas en orden: observable
   de fase, ventana de persistencia (su Tipo III: configuración mantenida
   >15 días), y geometría 3D (latitud eclíptica, no solo longitud).
4. Si Benjamín aprueba, PR futuro a HelioFisica-FTRT o a la Fundación con
   el detector y el informe, archivando las etiquetas a mano como
   historia, sin borrar su trabajo.

## 9. Prototipo mínimo (esta noche)

`src/geometria/detector_geometria.py`: detecta aspectos
(orbe ±6°) y figuras (orbe ±8°) para una fecha, calcula T y su percentil
mensual 1859–2024. Probado en sus fechas etiquetadas
(`results/geometria/prototipo_resultados.json`):

| Fecha | Etiqueta a mano | Detector (JPL) | T percentil |
|---|---|---|---|
| 1859-09-01 Carrington | GRAND_CROSS | **No hay gran cruz ni T.** Hay desfile de 5 (Urano–Júpiter–Saturno–Marte–Venus en 76,7°) y conjunción Venus–Marte–Saturno | 28 |
| 2003-10-29 Halloween | TRIANGLE / cuadratura Tierra–Venus–Júpiter | **Sin figura** con orbe ±8°; la cuadratura citada no está (Venus–Júpiter 106,6°, Tierra–Júpiter trígono 118,6°) | 64 |
| 2024-05-10 mayo 2024 | PARADE 6 planetas <90° | **Desfile confirmado**: 6 planetas en 79,8° | 20 |
| 2014-01-07 evento menor | (alineación S = 0,998) | Sin figura de tensión; conjunción Venus–Tierra–Júpiter a ~105° | **0,8** |

Lectura honesta, sin maquillar:

- **Sus etiquetas no se sostienen tal cual**, salvo el desfile de mayo
  2024, que es exacto. Carrington no fue una gran cruz con efemérides
  reales; fue más bien un agrupamiento con conjunción triple. Halloween
  no tiene la cuadratura etiquetada. Como los valores FTRT registrados,
  las etiquetas eran ilustrativas: la intención se rescata, la etiqueta
  se rehace con el detector.
- **La tensión T, en estas 4 fechas, no ordena la magnitud**: Halloween
  va en percentil 64, Carrington en 28, mayo 2024 en 20. Lo que sí se ve
  es el extremo bajo: enero 2014, el evento menor y alineación casi
  perfecta, cae en percentil **0,8** de tensión. Es coherente con la
  pista de hoy (alineación/coherencia alta ↔ evento menor), pero con
  n = 4 no se concluye nada: para eso está el contraste de §6.
- El detector funciona y es reproducible; la hipótesis queda preregistrada
  arriba, antes de mirar DONKI. Crear para refutar.

## 10. Qué necesita tu aprobación, Benjamín

1. Las definiciones y orbes de §3–§5 tal cual, o tu corrección de profe
   (tú conoces estos caminos: si la gran cruz pide otro orbe o entra otro
   planeta, se declara ahora, antes de mirar).
2. Lanzar el contraste DONKI + controles de §6.
3. Si sale señal o refutación, llevarlo a PR a tu repo con el informe,
   archivando etiquetas a mano como historia.
