# Preregistro del TFM en OSF Registries

Borrador del 12 de diciembre de 2026, adaptado a la plantilla Secondary Data Preregistration de OSF (van den Akker et al., 2021), que está pensada para datos que ya existen y son públicos, como los de este trabajo. Los apartados siguen el orden de las 25 preguntas de la plantilla, y cada uno lleva entre paréntesis el nombre de la pregunta en inglés para que copies el texto en el lugar correcto. Todas las decisiones abiertas del plan quedaron fijadas el 12 de diciembre de 2026. Solo queda la confirmación del final.

## Cómo se hace en la práctica

1. Crea una cuenta gratuita en osf.io. Conviene que sea con el mismo correo con que firmas el TFM y que la vincules a tu ORCID si tienes uno.
2. Crea un proyecto OSF con el título del TFM. El proyecto es la carpeta de trabajo, se puede editar siempre y puede quedar privado.
3. Sube al proyecto un zip del repositorio en la versión que vas a registrar. OSF permite conectar GitHub como complemento, pero un archivo propio en el proyecto asegura que la copia del código quede congelada con el registro, aunque el repositorio siga siendo privado.
4. Sube también este texto en PDF y el plan de trabajo vigente, para que queden congelados junto con el registro.
5. Desde el proyecto entra en Registrations, elige New registration y la plantilla Secondary Data Preregistration. Copia cada pregunta de este borrador. El formulario se guarda como borrador y lo puedes completar en varias sesiones.
6. Antes de enviar, decide el embargo. OSF permite dejar el registro oculto hasta cuatro años y hacerlo público después. Te sugiero un embargo hasta la defensa del TFM, porque la fecha del registro queda sellada igual y el contenido se publica cuando tú quieras.
7. Al enviar, OSF muestra un plazo breve para cancelar, que conviene leer en ese momento. Pasado ese plazo el registro es permanente. Se puede retirar, pero queda una constancia pública con el título y la fecha.
8. Anota el enlace y el DOI que asigna OSF. En el plan, en V.4, conviene citar el registro en lugar de decir solo que el plan quedará fechado con un commit.

Haz un último commit en el repositorio con este texto antes de registrar, y anota su identificador en la pregunta 18.

## Parte 1. Información del estudio (Study information)

### 1. Título provisorio (Working title)

Pronóstico probabilístico mensual del rendimiento de la soja por departamento en la provincia de Córdoba con datos públicos.

### 2. Autores (Authors)

Andrés Funes, autor del trabajo final de la Maestría en Big Data and Business Analytics de ADEN. Agrega tu ORCID si lo tienes.

### 3. Preguntas de investigación (Research questions)

¿Puede un pronóstico construido solo con datos públicos de clima, vegetación y del fenómeno El Niño-Oscilación del Sur (ENOS), emitido una vez por mes entre octubre y marzo, anticipar el rendimiento de la soja de cada departamento de Córdoba y la probabilidad de una campaña mala mejor que la tendencia del departamento y la frecuencia histórica de campañas malas? ¿Desde qué mes de la campaña lo hace, y cuánto le sirve a quien decide?

### 4. Hipótesis (Hypotheses)

Cada hipótesis se acompaña de la condición que la refutaría. Un resultado negativo bien medido también es un resultado válido. La justificación es que la relación entre el ENOS y los rendimientos pampeanos (Podestá et al., 1999) y los trabajos que relacionan índices de sequía con el rendimiento (Rubio et al., 2021) indican que una parte del riesgo es previsible durante la campaña.

Las pruebas principales usan el modelo principal, Ridge con distribución normal. Para H1, H2 y H4 se usa la emisión del 1 de febrero, que usa datos hasta el 31 de enero, y es la única prueba confirmatoria de cada una. Los demás meses se informan como curva de habilidad para H3 y no confirman H1, H2 ni H4.

- H1. Con información hasta cada mes de emisión, el pronóstico reduce el error respecto de la tendencia del departamento. Se refuta si el límite inferior del intervalo de confianza del 95 % del índice de habilidad de la ecuación (5) en la emisión de febrero, obtenido remuestreando campañas completas, es menor o igual a cero.
- H2. Las probabilidades de campaña mala están calibradas y mejoran a la frecuencia histórica. Se refuta si, en la emisión de febrero, el límite inferior del intervalo de confianza del 95 % del índice de habilidad de Brier, obtenido remuestreando campañas completas, es menor o igual a cero, o si la curva de confiabilidad queda fuera de las bandas de consistencia.
- H3. La habilidad del pronóstico crece a medida que avanza la campaña. En cada repetición del bootstrap se calcula el índice de habilidad de cada mes de emisión, de octubre a marzo, se ajusta una recta sobre esos seis valores y se guarda su pendiente. Se refuta si el límite inferior del intervalo del 95 % de esa pendiente es menor o igual a cero.
- H4. Para alguna razón entre el costo de protegerse y la pérdida evitable, usar el pronóstico conviene más que no usarlo. Se prueba en la emisión de febrero para una razón entre costo y pérdida de 0,15, que es la frecuencia de campañas malas con el percentil 15. Se refuta si el límite inferior del intervalo del 95 % del valor económico relativo en ese punto es menor o igual a cero. La curva completa, de 0 a 1, se informa como descriptiva.

El marco es frecuentista, con intervalos por remuestreo de campañas, y las cuatro hipótesis son direccionales.

## Parte 2. Descripción de los datos (Data description)

### 5. Conjuntos de datos (Name and description of dataset(s))

- Estimaciones agrícolas de la Secretaría de Agricultura, Ganadería y Pesca (SAGyP). Superficie sembrada y cosechada, producción y rendimiento por departamento, para todos los cultivos desde 1969/70. Se usa la categoría soja total de la provincia de Córdoba, campañas 2000/01 a 2024/25.
- CHIRPS versión 3, precipitación en grilla de 0,05 grados.
- ERA5-Land, temperatura y humedad del suelo en grilla de 0,1 grados.
- MOD13Q1 versión 6.1, NDVI y EVI cada 16 días a 250 m, y MOD11A2 versión 6.1, temperatura de superficie cada ocho días a 1 km, para el TVDI.
- Índice RONI del Climate Prediction Center, para la fase del ENOS.
- Mapa Nacional de Cultivos del INTA, como máscara de soja, desde 2018/19.
- Límites departamentales del Instituto Geográfico Nacional.

### 6. ¿Los datos son de acceso abierto? (Is the data openly available?)

Sí. Todas las fuentes son públicas y gratuitas. ERA5-Land y los productos MODIS piden un registro gratuito previo. La serie de la SAGyP tiene licencia CC BY 4.0.

### 7. Acceso a los datos (Data access)

- SAGyP, datos.gob.ar, conjunto Estimaciones agrícolas, archivo estimaciones-agricolas-2026-03.csv.
- CHIRPS, sitio de descarga del Climate Hazards Center de la Universidad de California en Santa Bárbara.
- ERA5-Land, Climate Data Store de Copernicus.
- MOD13Q1 y MOD11A2, NASA Earthdata.
- RONI, tabla del Climate Prediction Center de la NOAA.
- Mapa Nacional de Cultivos, Zenodo, doi 10.5281/zenodo.8286326.

### 8. Fechas de descarga y acceso (Date of download)

- SAGyP, archivo de marzo de 2026. Se leyó por primera vez y se descargó el 8 de diciembre de 2026.
- NASA POWER, climatología de lluvia de 2001 a 2025, consultada el 11 de diciembre de 2026 para describir el área de estudio. No forma parte del pronóstico.
- CHIRPS, ERA5-Land, MODIS, RONI y el Mapa Nacional de Cultivos todavía no se descargaron.

Confirma estas fechas con las de tus archivos.

### 9. Obtención de los datos (Data collection)

La SAGyP elabora sus estimaciones con las delegaciones provinciales, a partir de relevamientos y consultas a informantes locales, y las consolida al cierre de cada campaña. El rendimiento se calcula sobre la superficie cosechada, por lo que no refleja los lotes perdidos que no se cosechan. CHIRPS combina estimaciones satelitales con estaciones de superficie. ERA5-Land es un reanálisis, un modelo de superficie forzado por la atmósfera de ERA5. MODIS proviene del satélite Terra, que dejó de observar el 1 de diciembre de 2026, aunque su archivo histórico sigue disponible.

Las variables en grilla se resumen por departamento promediando los píxeles con soja según la máscara del INTA. Se usa una sola máscara para toda la serie, la unión de los píxeles con soja de todos los mapas del INTA disponibles desde 2018/19. Para las campañas anteriores eso supone que la soja ocupaba los mismos lotes, lo que es una limitación del trabajo.

### 10. Libro de códigos y documentación (Codebooks)

La documentación de cada fuente está en su sitio. De la SAGyP se usan las columnas cultivo, anio (primer año de la campaña, 2022 es la campaña 2022/23), campania, provincia_id, departamento y rendimiento_kgxha, además de las superficies. De las demás fuentes se usan las variables descritas en la pregunta 12.

## Parte 3. Variables (Variables)

### 11. Variables manipuladas (Manipulated variables)

Ninguna. Es un estudio observacional con datos secundarios.

### 12. Variables medidas (Measured variables)

- Variable a pronosticar. Rendimiento de soja total sobre superficie cosechada, en kg/ha, por departamento y campaña, expresado como anomalía relativa respecto de la tendencia, A igual a (R menos T) dividido T, ecuación (1).
- Tendencia. Lineal, ajustada por departamento solo con las campañas anteriores a la que se pronostica.
- Campaña mala. Anomalía relativa por debajo del percentil 15 de las anomalías relativas de las campañas previas del mismo departamento, calculadas como residuos de la tendencia ajustada con esas campañas. Se informan también los percentiles 10 y 20.
- Variables explicativas por departamento y mes de emisión, calculadas con información disponible hasta el último día del mes anterior a la emisión, de CHIRPS, ERA5-Land, MODIS y del ENOS, expresadas como anomalía respecto de su climatología, calculada solo con campañas previas.

Variables explicativas confirmatorias. Son cinco, todas por departamento, promediando solo los píxeles con soja, expresadas como anomalía respecto de la climatología de las campañas previas y calculadas con datos hasta el último día del mes anterior a cada emisión. Los acumulados empiezan el 1 de octubre, sin doble peso para ningún mes.

1. Lluvia acumulada desde el 1 de octubre, de CHIRPS, como anomalía en porcentaje.
2. Humedad del suelo de 0 a 100 cm, promedio del último mes, de ERA5-Land, como anomalía estandarizada.
3. Días con temperatura máxima mayor a 35 grados acumulados desde el 1 de diciembre, de ERA5-Land. Vale cero en las emisiones de octubre a diciembre.
4. NDVI medio del último mes, de MOD13Q1, como anomalía estandarizada, desde la emisión de diciembre.
5. RONI del último trimestre móvil publicado por el Climate Prediction Center.

La lluvia del último mes, el EVI máximo desde el 1 de diciembre y el TVDI medio del último mes se calculan solo como análisis exploratorio y no entran en la prueba de las hipótesis. Se limita la lista porque con 15 campañas evaluadas y alta correlación entre departamentos, más variables aumentan el riesgo de sobreajuste y varias serían redundantes entre sí. La versión final de CHIRPS de cada mes se publica a mediados del mes siguiente, de modo que en tiempo real la lluvia del último tramo saldría de la versión preliminar. La evaluación retrospectiva usa la versión final, y eso se declara como limitación.

Umbral principal. El umbral principal de campaña mala es el percentil 15 descrito arriba. Se descarta el umbral fijo acordado con aseguradoras y bancos que preveía el plan, porque ese acuerdo no se puede obtener antes de este registro. Los percentiles 10 y 20 se informan como sensibilidad.

Forma de la tendencia. La tendencia es lineal en todos los departamentos, ajustada en cada paso de la ventana creciente solo con las campañas anteriores a la evaluada. La tendencia cuadrática se informa como análisis de sensibilidad. Es la misma forma que usó la línea base de la sección V.3.

### 13. Unidades de análisis y tamaño de la muestra (Unit of analysis and sample size)

La unidad es el par departamento y campaña. Se incluyen los 19 departamentos de Córdoba con serie completa de rendimiento entre 2000/01 y 2024/25, que reúnen el 99,5 % de la superficie sembrada con soja. Se excluyen de la evaluación los seis departamentos con serie incompleta, Pocho, San Alberto, San Javier, Sobremonte, Cruz del Eje y Minas, que se describen por separado.

La evaluación usa una ventana creciente. La primera campaña evaluada es 2010/11, con diez campañas previas, y cada campaña siguiente suma la anterior al entrenamiento, hasta 2024/25. Son 285 pares evaluados por mes de emisión, de octubre a marzo. El tamaño está dado por los datos, porque MODIS comienza en febrero de 2000 y la última campaña consolidada de la SAGyP es 2024/25. Si la SAGyP publica 2025/26 durante el trabajo, se informará aparte, como evaluación adicional fuera del registro.

### 14. Datos faltantes (Missing data)

Los 19 departamentos no tienen faltantes de rendimiento. Si una variable explicativa falta en un departamento y mes, por ejemplo por nubes en MODIS, se usa la última observación disponible dentro del mismo mes y, si no hay ninguna, se informa el caso.

### 15. Valores atípicos (Outliers)

No se excluye ninguna campaña por atípica. Las campañas extremas, como 2022/23, son justamente los eventos que el pronóstico debe anticipar. El tamaño de la muestra no cambia.

### 16. Ponderaciones (Sampling weights)

No hay pesos muestrales, porque se usan todos los departamentos con serie completa. En las métricas cada par departamento y campaña pesa lo mismo.

Como análisis de sensibilidad se informan también las métricas ponderadas por la superficie sembrada de cada departamento.

## Parte 4. Conocimiento de los datos (Knowledge of data)

### 17. Trabajos previos con estos datos (Prior publication/dissemination)

No hay publicaciones ni presentaciones previas con estos datos. El único antecedente es el propio plan de trabajo del TFM, entregado al tutor en diciembre de 2026, que incluye la exploración de la sección V.2 y la línea base de la sección V.3.

### 18. Conocimiento previo de los datos (Prior knowledge)

Antes de este registro se hizo lo siguiente.

- Se exploró la serie de rendimiento de la SAGyP (sección V.2 del plan). Se calcularon, con una tendencia lineal ajustada a toda la serie y solo con fines descriptivos, la tendencia, el desvío de la anomalía y la peor campaña de cada departamento, la correlación entre las anomalías de los departamentos, que en promedio es de 0,63, y la proporción entre superficie cosechada y sembrada. Se sabe, por lo tanto, que 2022/23 fue la peor campaña de la serie y que las campañas malas llegan juntas en toda la provincia.
- Se calculó la línea base de la sección V.3, con tendencia lineal y ventana creciente y con la frecuencia histórica de campañas malas con el percentil 15, sobre los 285 pares de 2010/11 a 2024/25. El código está en el repositorio github.com/anfunes649-cpu/tfm-pronostico-rendimiento, versión 44d0b98. Resultados, raíz del error cuadrático medio 757 kg/ha, error absoluto medio 579 kg/ha y 43 campañas malas, un 15,1 %, 38 de ellas en 2011/12, 2017/18, 2021/22 y 2022/23.
- Para describir el área de estudio se compararon, entre departamentos, el rendimiento medio y su desvío con la lluvia media de octubre a marzo de NASA POWER, de 2001 a 2025. Fue una comparación transversal de promedios de 19 departamentos, en la que la lluvia se asoció con mayor rendimiento medio y menor variabilidad. No usa la relación año a año entre clima y rendimiento, que es la que el pronóstico explota, y NASA POWER no es una de las fuentes del pronóstico.
- Como conocimiento general del sector agropecuario, se sabe que la campaña 2022/23 fue una sequía asociada a La Niña. Ese conocimiento no surge de ningún análisis propio que cruce clima y rendimiento.
- No se descargaron todavía CHIRPS, ERA5-Land, MODIS ni el RONI, y no se ajustó ningún modelo que relacione variables explicativas con el rendimiento campaña por campaña.

Lo que ya se sabe del rendimiento puede influir en decisiones como el umbral de campaña mala o la forma de la tendencia, y saber qué campañas fueron malas puede influir en la elección de variables explicativas. Para limitar ese sesgo, esas decisiones quedan fijadas en este registro antes de tocar los datos de clima y vegetación, y sus alternativas se informan como análisis de sensibilidad.

## Parte 5. Análisis (Analyses)

### 19. Modelos estadísticos (Statistical models)

- Modelo principal. Regresión Ridge que estima la anomalía relativa esperada por departamento y mes de emisión. La distribución del pronóstico es normal, centrada en esa estimación, con una dispersión calculada con los errores del modelo en la validación temporal interna de cada ventana. De ella sale la probabilidad de campaña mala.
- Comparaciones. Ridge con términos cuadráticos, LightGBM, regresión por cuantiles, predicción conforme y el objetivo de cuantiles de LightGBM.
- Referencias. Tendencia del departamento, frecuencia histórica de campañas malas, climatología condicionada al ENOS, TVDI de Rubio et al. (2021) evaluado fuera de muestra y estimaciones mensuales de la SAGyP para la provincia.
- Cada modelo se reentrena en cada paso de la ventana creciente con las campañas anteriores a la evaluada. Las predicciones de anomalía se vuelven a expresar en kg/ha multiplicando por la tendencia.
- Métricas por hipótesis. H1, índice de habilidad sobre el error cuadrático medio respecto de la tendencia, ecuación (5), con raíz del error cuadrático medio y error absoluto medio en kg/ha. H2, puntaje de Brier, ecuación (6), índice de habilidad de Brier respecto de la frecuencia histórica, ecuación (7), curva de confiabilidad y descomposición de Murphy. H3, índice de habilidad por mes de emisión y pendiente de esa curva. H4, valor económico relativo del modelo de costo y pérdida, ecuación (9), en la razón 0,15 como prueba principal y para razones de 0 a 1 como curva descriptiva. Además, CRPS en kg/ha, ecuación (8), para la distribución completa.

La penalización de Ridge se elige en cada ventana con una validación temporal interna, que solo usa las campañas de esa ventana, entre 13 valores de 0,001 a 1.000 en escala logarítmica. LightGBM usa una configuración fija, sin búsqueda, con 100 árboles, profundidad máxima de tres, tasa de aprendizaje de 0,05 y al menos 20 casos por hoja.

Se ajusta un solo modelo para los 19 departamentos, sin el departamento como variable, porque la anomalía relativa ya los pone en la misma escala.

### 20. Tamaño del efecto (Effect size)

No se predice un tamaño de efecto ni se fija un efecto mínimo de interés. Basta con que el límite inferior del intervalo del 95 % quede por encima de cero.

### 21. Potencia estadística o precisión (Statistical power)

No se hace un cálculo de potencia, porque la muestra está fijada por los datos disponibles. La precisión está limitada por el número de campañas y no por el de pares. Con una correlación media de 0,63 entre departamentos, los 19 departamentos de una campaña aportan tanta información como uno o dos independientes, de modo que el tamaño efectivo se acerca a las 15 campañas evaluadas. Por eso se esperan intervalos amplios, sobre todo para H2, donde los 43 casos se concentran en cuatro campañas.

### 22. Criterios de inferencia (Inference criteria)

Intervalos del 95 % por bootstrap que remuestrea campañas completas con reposición, cada una con sus 19 departamentos, entre los percentiles 2,5 y 97,5. Las hipótesis son direccionales y se evalúan con el límite inferior del intervalo. No se corrige por comparaciones múltiples, porque se fija de antemano una sola prueba principal por hipótesis, y el resto se informa como descriptivo.

Se usan 2.000 repeticiones con semilla 2026. Las bandas de consistencia de la curva de confiabilidad se calculan por remuestreo (Bröcker y Smith, 2007), con cinco intervalos de probabilidad, de 0 a 0,1, de 0,1 a 0,2, de 0,2 a 0,3, de 0,3 a 0,5 y de 0,5 a 1.

### 23. Incumplimiento de supuestos (Assumption violations)

Si la distribución de los errores es asimétrica, la distribución normal se compara con las alternativas por cuantiles y conformes, pero la prueba principal se mantiene con el modelo registrado. La dispersión de la distribución normal es el desvío estándar de los errores de la validación temporal interna de cada ventana. La regresión isotónica, aprendida solo con campañas pasadas, no entra en las pruebas principales y se informa como sensibilidad. Si un modelo no converge en alguna ventana, se informa y se usa la tendencia como pronóstico en ese paso.

### 24. Pruebas de robustez (Reliability and robustness testing)

Se repite el análisis principal con los percentiles 10 y 20, con rendimiento sobre superficie sembrada, con la serie de soja de primera, con tendencia cuadrática y con métricas ponderadas por superficie sembrada. Si las conclusiones se mantienen, el resultado se considera robusto a esas elecciones.

### 25. Análisis exploratorios (Exploratory analysis)

Se presentarán como exploratorios los modelos con la lluvia del último mes, el EVI máximo y el TVDI agregados a las cinco variables confirmatorias, la comparación entre los modelos alternativos, los resultados por departamento, los meses de emisión distintos del principal, la evaluación de la campaña 2025/26 si se publica y cualquier análisis que no figure en este registro. Si hace falta apartarse del plan, el cambio se informará con su justificación y se presentarán los resultados con y sin la modificación.

## Antes de enviar

PENDIENTE. Confirma que la pregunta 18 incluye todo lo que ya miraste de los datos. Si en algún momento viste lluvia, NDVI u otra variable de una campaña puntual junto con su rendimiento, agrégalo. Es mejor declarar de más que de menos.
