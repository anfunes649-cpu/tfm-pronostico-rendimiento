# Precisiones y desvíos respecto del preregistro (osf.io/ev4ud)

Cada entrada se fijó antes de correr el análisis al que se aplica, salvo donde se indica.

| Fecha | Tema | Precisión o desvío | Motivo |
|---|---|---|---|
| 17 dic 2026 | Máscara de soja | Unión de los mapas del INTA llevada a la grilla MODIS de 250 m; píxel de soja si al menos la mitad de su superficie es soja | El preregistro no fija la resolución |
| 18 dic 2026 | Humedad del suelo | Promedio de las tres capas de ERA5-Land (0-7, 7-28 y 28-100 cm) ponderado por su espesor | ERA5-Land no da la capa de 0 a 100 cm |
| 18 dic 2026 | NDVI | Promedio de las imágenes MOD13Q1 de 16 días que caen en el mes | El preregistro no fija la agregación mensual |
| 18 dic 2026 | Días de calor | Anomalía como diferencia en días respecto del promedio de las campañas previas | El preregistro no fija la forma de la anomalía |
| 18 dic 2026 | RONI | Último trimestre publicado al día 1 de cada emisión (oct JJA, nov JAS, dic ASO, ene SON, feb OND, mar NDJ) | Disponibilidad real del dato |
| 18 dic 2026 | Variables sin dato | Lluvia acumulada en octubre, días de calor de octubre a diciembre y NDVI en octubre y noviembre no entran al modelo de esas emisiones | Valen cero o no existen todavía |
| 18 dic 2026 | Entrenamiento | Desde 2002/03, porque 2000/01 y 2001/02 no tienen campañas previas para la climatología | Consecuencia de calcular anomalías solo con campañas previas |
| 18 dic 2026 | Validación interna | La tendencia de cada corte interno se ajusta solo con campañas previas a ese corte (corrige una fuga de información detectada antes de las pruebas finales) | Evitar usar información futura |
| 18 dic 2026 | Referencia ENOS | Si la fase del ENOS tiene menos de tres campañas previas, se usan todas las campañas previas | Con una o dos campañas el promedio no es informativo |
| 18 dic 2026 | Métricas ponderadas | Peso de cada par departamento y campaña igual a la superficie sembrada de esa misma campaña | Es una métrica de evaluación, no un dato del pronóstico |
| 20 dic 2026 | TVDI | LST diurna MOD11A2 v6.1 (calidad buena u otra) y NDVI MOD13Q1 promediados en el mes, en la grilla MODIS de 250 m sobre la máscara de soja. Bordes seco y húmedo como rectas de los percentiles 99 y 1 de la LST en tramos de NDVI de 0,02 (NDVI ≥ 0,2, al menos 100 píxeles), con todos los píxeles de soja de la provincia en cada mes; el borde seco desde el tramo más caliente hacia NDVI altos | El preregistro no fija cómo se estiman los bordes del triángulo |
| 20 dic 2026 | TVDI | Entra desde la emisión de diciembre (TVDI de noviembre), como el NDVI; anomalía estandarizada con las campañas previas; sigma de los cinco últimos cortes internos | Mismo tratamiento que el NDVI y que el modelo principal |
| 20 dic 2026 | Bolsa de Cereales de Córdoba | Se omite la comparación con sus estimaciones. Publica una primera estimación provincial de producción y rendimiento en febrero, pero no hay un archivo de esas estimaciones para 2010/11 a 2024/25; sus estadísticas en línea solo traen valores finales desde 2018/19 | Desvío. El dato no está disponible como serie |
| 12 dic 2026 | Comparación con la SAGyP, desvío | Se reemplaza por la Bolsa de Cereales de Córdoba (decidido después de registrar) | La SAGyP no publica estimaciones de rendimiento de soja entre octubre y marzo |
| 20 dic 2026 | Anomalías con pocas campañas previas, sensibilidad | Variante que exige al menos cinco campañas previas para calcular las anomalías (entrenamiento efectivo desde 2005/06); se informan las pruebas con y sin el cambio | Detectado después de las pruebas principales. En 2002/03, con dos campañas previas, las anomalías estandarizadas de humedad y NDVI salen extremas (hasta −2.477 y 408) |
| 20 dic 2026 | Anomalías con pocas campañas previas, sensibilidad | En esa variante, la validación interna de la ventana de 2010/11 usa cuatro cortes en lugar de cinco, porque el primer año de entrenamiento no tiene campañas previas | Consecuencia del entrenamiento desde 2005/06 |
