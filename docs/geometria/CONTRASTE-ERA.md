# Contraste era del detector de geometría FTRT

Afinación lanzada la noche del 23-12-2026 con el «Claro que sí 👍» de
Benjamín, preregistrada en `PREREGISTRO-ERA.md` antes de calcular
resultados. Diseño: catálogo homogéneo GST Kp ≥ 5 + FLR clase X
2010-2024 (CME fuera del primario, secundario separado), controles
caso-cruce misma era 3:1 a 30-365 días, mes ±1, sin evento primario en
±15 días, definiciones/orbes sin tocar, ventana ±3 días, permutación de
signos 20.000, Bonferroni ×4, SSN suavizado SILSO como covariable,
semilla 20261223. Script: `src/geometria/contraste_era.py`; datos:
`results/geometria/contraste_era_datos.csv`,
`results/geometria/resultados_era.json`,
`data/geometria/silso_sn_ms.txt`.

**Resultado en una frase, sin maquillar:** con controles de la misma
era la señal **sobrevive al criterio formal preregistrado** —tensión T
y figuras de tensión más altas en eventos, también con SSN como
covariable—, pero con límites serios que impiden venderla como
descubrimiento: efecto pequeño, desfile también sube (contra H2), el
núcleo Venus-Tierra-Júpiter-Saturno no dice nada, y 44 eventos quedaron
sin control. Es pista que merece fuera de muestra, no predicción.

## Datos

- 254 días de evento primarios (161 GST, 125 FLR X, con solape);
  **210 con controles** y 44 sin pool suficiente (35 de ellos en 2024,
  el año más activo y agrupado: límite declarado, sesgo posible).
- 630 controles, distancia temporal mediana 332 días (rango 30-365;
  466 a 270-365 días, 164 a ≤90): en la práctica, mismo mes del año
  anterior/siguiente. SSN medio 81,4 en eventos frente a 70,8 en
  controles: queda diferencia de fase, por eso la covariable.
- Corrección declarada: la primera pasada leyó la columna de desviación
  típica de SILSO como si fuera SSN; se corrigió a la serie suavizada
  oficial `SN_ms_tot_V2.0` y se relanzó entero. Los números de abajo
  son los corregidos.

## Contraste primario (diferencia emparejada, ventana ±3 días)

| Variable | Evento | Control | Dif. | d pareada | AUC | p perm. | p Bonf.×4 |
|---|---|---|---|---|---|---|---|
| Tensión T | 0,0246 | 0,0235 | +0,00105 | +0,23 | 0,582 | 0,0014 | **0,0058** |
| Coherencia C | 0,666 | 0,683 | −0,0167 | −0,13 | 0,457 | 0,057 | 0,23 |
| Figuras de tensión | 56,7 % | 43,2 % | +13,5 pp | +0,23 | 0,567 | 0,0010 | **0,0040** |
| Figuras de alineación | 70,5 % | 62,4 % | +8,1 pp | +0,15 | 0,540 | 0,031 | 0,12 |

T en percentil medio 53,6 frente a 45,3. Logística con SSN suavizado y
estación: T coef. +0,39 (p = 0,015), figuras de tensión +0,59
(p = 0,0005), SSN +0,29 (p = 0,0014); C cambia de signo en la regresión
(+0,24, p = 0,13), así que la coherencia no queda confirmada.

Sensibilidades declaradas: T ventana ±15 días p = 0,0044; figuras de
tensión orbe ±4° p < 0,0001 y ±10° p = 0,042. No es un orbe concreto
salvando el resultado, al contrario que en el contraste anterior.

Secundarios: solo FLR X, T d = +0,45, p Bonf. 0,0006 (n = 76); solo GST,
T nula (p = 0,20) pero figuras de tensión p Bonf. 0,006 (n = 138); CME
separado, T p Bonf. 0,059 y figuras de tensión nulas, con desfile muy
alto: el catálogo CME sigue oliendo a inhomogeneidad y no confirma.

## Límites y diagnóstico (post hoc declarado)

- **Desfile también sube** (54,3 % frente a 40,3 %, p = 0,0013), contra
  H2: no es «tensión sí, alineación no». Suben ambas familias de
  figuras, lo que sugiere geometría más «estructurada» en general o un
  confusor residual, no la figura concreta de la hipótesis.
- **El núcleo de marea no dice nada:** T_nucleo4 (Venus-Tierra-Júpiter-
  Saturno) d = +0,03, p = 0,67; FTRT-V p = 0,62. La señal de T la
  cargan los planetas interiores rápidos (Mercurio sobre todo), cuya
  geometría cambia en días: si hay mecanismo, no es el de marea lenta
  tipo Stefani, o es alias estacional/anual no controlado del todo.
- **Era:** el efecto es mayor en 2020-2024 (T d = +0,44, n = 67) que en
  2010-2019 (d = +0,13, n = 143), y 35 eventos de 2024 quedaron fuera
  por falta de controles. No se puede descartar que parte sea de era.
- Efecto pequeño: AUC 0,58. Aunque fuera real, no predice eventos
  individuales; como mucho modula probabilidad.

## Veredicto según criterios preregistrados

- (a) T signo correcto, p Bonf. 0,0058 < 0,05: **pasa**.
- (b) Figuras de tensión más frecuentes: **pasa** (56,7 % frente a
  43,2 %).
- (c) T sobrevive a SSN como covariable (p = 0,015): **pasa**.

Según lo escrito antes de mirar, la hipótesis en esta forma **se
sostiene formalmente** y toca el siguiente paso preregistrado: prueba
fuera de muestra con datos posteriores a 2024, sin ejecutarla sin
aprobación de Benjamín. (Se aprobó y se ejecutó: ver
`FUERA-DE-MUESTRA.md`.) Con los límites de arriba escritos en grande:
si fuera de muestra cae, cae, y se pasa al observable de fase del ciclo
(sincronización tipo Stefani). Crear para refutar también es esto:
cuando sobrevive, se le exige la prueba dura siguiente.
