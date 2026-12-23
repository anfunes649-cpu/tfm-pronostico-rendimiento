# Pronóstico probabilístico del rendimiento de la soja por departamento de Córdoba

Código y datos del trabajo final de la Maestría en Big Data and Business Analytics de ADEN, de Andrés Miguel Funes Fontana.

El trabajo pronostica, el primer día de cada mes entre octubre y marzo, el rendimiento de la soja y la probabilidad de una campaña mala en 19 departamentos de la provincia de Córdoba, Argentina, solo con datos públicos. La evaluación es fuera de muestra, con ventana creciente, en las campañas 2010/11 a 2024/25.

El plan de análisis se registró en OSF antes de descargar los datos de clima y vegetación, https://doi.org/10.17605/OSF.IO/EV4UD.

## Versiones que cita el trabajo

| Versión | Fecha | Contenido |
|---|---|---|
| 44d0b98 | 12 de diciembre de 2026 | Línea base de tendencia y frecuencia de campañas malas (sección V.3, Tabla 7, Anexo B) |
| 8647634, etiqueta registro-osf | 12 de diciembre de 2026 | Texto del plan registrado en OSF (Anexo A) |
| 90a7b01 | 22 de diciembre de 2026 | Código de los resultados y del prototipo del boletín (capítulo VII, Anexo C) |

Después de la versión 90a7b01 se agregaron los datos, las salidas y el logo del boletín, y se corrigió una ruta de archivo en modelo/intervalos.py. Ningún cálculo cambió.

## Contenido

| Carpeta o archivo | Qué tiene |
|---|---|
| linea_base | Línea base con ventana creciente y serie de la SAGyP |
| panel | Extracción de las variables en Google Earth Engine y armado de las anomalías por emisión |
| modelo | Modelo Ridge, pruebas de las hipótesis, modelos de comparación, referencias y análisis de sensibilidad |
| boletin | Generador del boletín y las dos emisiones del prototipo |
| preregistro | Texto del plan registrado, en español y en inglés |
| desvios_preregistro.md | Precisiones y desvíos respecto del plan, con su fecha y su motivo |
| registro_accesos.md | Fecha de cada acceso a los datos |
| DATOS.md | Fuente y condiciones de uso de cada archivo de datos |
| LICENSE | Condiciones de uso del código |

## Cómo reproducir los resultados

Los datos ya extraídos están en el repositorio, así que no hace falta una cuenta de Google Earth Engine.

```
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cd linea_base
python linea_base.py

cd ../panel
python emisiones.py

cd ../modelo
python modelo.py
python pruebas.py
python presentaciones.py
python referencias.py
python tvdi_referencia.py
python exploratorios.py
python comparaciones.py
python cuantiles.py
python sensibilidad.py
python sensibilidad_anomalias.py
python figuras.py

cd ../boletin
python boletin.py
```

El orden importa, porque cada paso lee lo que escribe el anterior. Los últimos modelos de comparación y los análisis de sensibilidad pueden tardar varios minutos cada uno.

Para volver a extraer las variables con panel.py y tvdi.py hace falta un proyecto propio de Google Earth Engine, con los límites departamentales y los mapas del INTA cargados como recursos, y reemplazar en panel.py el nombre del proyecto.

## Condiciones de uso

© 2026 Andrés Miguel Funes Fontana. Todos los derechos reservados. Se permite leer y ejecutar este código solo para verificar los resultados del trabajo final. Cualquier otro uso, copia, modificación o distribución requiere autorización previa y por escrito del autor.

Para pedir la autorización, abre una consulta en la pestaña [Issues](https://github.com/anfunes649-cpu/tfm-pronostico-rendimiento/issues) de este repositorio y explica brevemente el uso previsto.

Los datos de terceros conservan las condiciones de su fuente, detalladas en DATOS.md. El texto del plan registrado en OSF (carpeta preregistro) tiene licencia Creative Commons Attribution 4.0.
