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
