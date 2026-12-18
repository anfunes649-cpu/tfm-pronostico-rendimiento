# Registro de accesos a los datos

Este archivo deja constancia, con fecha, de cada vez que se abrieron, consultaron o descargaron datos del TFM, y de qué se vio en cada caso. Sirve para respaldar la pregunta 18 del preregistro (conocimiento previo de los datos) y para demostrar después que las variables de clima y vegetación no se miraron antes del registro.

Regla. Cada acceso nuevo se anota en una fila antes de cerrar la sesión, y el archivo se guarda en el repositorio con un commit.

| Fecha | Fuente | Qué se hizo | Qué se vio | Relación con el rendimiento |
|---|---|---|---|---|
| 8 de diciembre de 2026 | SAGyP, Estimaciones agrícolas (estimaciones-agricolas-2026-03.csv) | Lectura y descarga del CSV | Rendimiento, superficie y producción de soja por departamento | Es la variable a pronosticar; exploración descriptiva en V.2 |
| 8 al 12 de diciembre de 2026 | SAGyP | Línea base de la sección V.3 (repositorio, versión 44d0b98) | Errores de la tendencia y campañas malas con el percentil 15 | Solo rendimiento, sin variables explicativas |
| 11 de diciembre de 2026 | NASA POWER | Consulta de la lluvia media de octubre a marzo, 2001 a 2025 | Promedios por departamento, para describir el área de estudio | Comparación transversal entre departamentos; no es fuente del pronóstico |
| 15 de diciembre de 2026 | Google Earth Engine, colección MODIS/061/MOD13Q1 | Configuración del proyecto tfm-soja-cordoba y prueba de conexión | Solo la cantidad de imágenes de la colección, 616. No se leyó ni se descargó ningún valor de NDVI, EVI u otra variable | Ninguna |
| 17 de diciembre de 2026 | INTA, Mapas Nacionales de Cultivos de verano 2018/19 a 2024/25; IGN, límites departamentales | Descarga y carga en Earth Engine | Máscara de soja (unión de las siete campañas, 8,69 millones de ha) | Ninguna |
| 17 y 18 de diciembre de 2026 | CHIRPS V3, ERA5-Land y MOD13Q1 en Earth Engine | Prueba de las funciones con enero de 2024 | Lluvia, humedad, días de calor, NDVI y EVI de enero de 2024 por departamento | Sin rendimiento |
| 18 de diciembre de 2026 | CHIRPS V3, ERA5-Land y MOD13Q1 | Exportación del panel mensual, septiembre a febrero, 2000/01 a 2024/25 (repositorio, versiones 872aecd y d216a04) | Controles de completitud y anomalías de Calamuchita en 2022/23 | Sin rendimiento; no se ajustó ningún modelo |
| 18 de diciembre de 2026 | Climate Prediction Center, RONI (RONI.ascii.txt) | Descarga | Valores de 2010, 2015 y 2022 como control de signo | Sin rendimiento |
