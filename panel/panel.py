import ee
ee.Initialize(project="tfm-soja-cordoba")

A = "projects/tfm-soja-cordoba/assets/"
deptos = ee.FeatureCollection(A + "deptos_cordoba")

# Mapas de verano del INTA. Soja = 11, salvo 2018/19 (1 Soja 1ra y 2 CI-Soja)
MAPAS = {"2018_19": "mnc_2018-2019_V1R1", "2019_20": "mnc-verano-2020",
         "2020_21": "verano-2021", "2021_22": "MNC_verano2022",
         "2022_23": "MNC_verano-2023", "2023_24": "MNC_verano-2024",
         "2024_25": "MNC_ver25"}

def soja(campania, nombre):
    i = ee.Image(A + nombre).select(0)
    s = i.eq(1).Or(i.eq(2)) if campania == "2018_19" else i.eq(11)
    return s.unmask(0)

# Unión de las siete campañas, a 30 m
union = ee.ImageCollection([soja(c, n) for c, n in MAPAS.items()]).max().setDefaultProjection(ee.Image(A + "MNC_ver25").projection())

# Precisión para la V.4 (no está en el preregistro): se pasa a la grilla de
# MODIS de 250 m y es soja el píxel con al menos la mitad de su superficie en soja
modis = ee.ImageCollection("MODIS/061/MOD13Q1").first().projection()
fraccion = union.reduceResolution(ee.Reducer.mean(), maxPixels=128)
mascara = fraccion.gte(0.5).selfMask().rename("soja")

if __name__ == "__main__":
    ha = mascara.multiply(ee.Image.pixelArea()).divide(1e4)
    r = ha.reduceRegions(collection=deptos, reducer=ee.Reducer.sum(), crs=modis, tileScale=4).getInfo()
    filas = sorted((f["properties"]["in1"], round(f["properties"].get("sum", 0) / 1e3)) for f in r["features"])
    for cod, miles in filas:
        print(cod, miles, "mil ha")
    print("Total", sum(m for _, m in filas), "mil ha")

# Paso 4. Variables mensuales
def lluvia(anio, mes):
    """Lluvia total del mes en mm (CHIRPS, péntadas)"""
    ini = ee.Date.fromYMD(anio, mes, 1)
    fin = ini.advance(1, "month")
    col = ee.ImageCollection("UCSB-CHC/CHIRPS/V3/PENTAD").select("precipitation")
    return col.filterDate(ini, fin).sum().rename("lluvia")

def humedad(anio, mes):
    """Humedad del suelo 0-100 cm, promedio del mes en m3/m3 (ERA5-Land)"""
    img = ee.ImageCollection("ECMWF/ERA5_LAND/MONTHLY_AGGR") \
        .filterDate(ee.Date.fromYMD(anio, mes, 1), ee.Date.fromYMD(anio, mes, 1).advance(1, "month")).first()
    c1, c2, c3 = [img.select(f"volumetric_soil_water_layer_{k}") for k in (1, 2, 3)]
    return c1.multiply(7).add(c2.multiply(21)).add(c3.multiply(72)).divide(100).rename("humedad")

def calor(anio, mes):
    """Días del mes con temperatura máxima mayor a 35 °C (ERA5-Land diario)"""
    ini = ee.Date.fromYMD(anio, mes, 1)
    col = ee.ImageCollection("ECMWF/ERA5_LAND/DAILY_AGGR").select("temperature_2m_max")
    return col.filterDate(ini, ini.advance(1, "month")).map(lambda i: i.gt(308.15)).sum().rename("calor")

def verdor(anio, mes):
    """NDVI y EVI medios del mes, de 0 a 1 (MOD13Q1, 16 días a 250 m)"""
    ini = ee.Date.fromYMD(anio, mes, 1)
    col = ee.ImageCollection("MODIS/061/MOD13Q1").select(["NDVI", "EVI"])
    return col.filterDate(ini, ini.advance(1, "month")).mean().multiply(0.0001)

def mensual(anio, mes):
    """Imagen del mes con las cinco variables como bandas, sobre la máscara de soja"""
    return ee.Image.cat([lluvia(anio, mes), humedad(anio, mes), calor(anio, mes),
                         verdor(anio, mes)]).updateMask(mascara) \
        .set("anio", anio, "mes", mes)

# Paso 5. Tabla de septiembre a febrero, campañas 2000/01 a 2024/25
MESES = [9, 10, 11, 12, 1, 2]

def tabla_mes(campania, mes):
    anio = campania if mes >= 9 else campania + 1
    fc = mensual(anio, mes).reduceRegions(collection=deptos, reducer=ee.Reducer.mean(),
                                         crs=modis, tileScale=4)
    return fc.map(lambda f: ee.Feature(None, f.toDictionary(["in1", "lluvia", "humedad",
                  "calor", "NDVI", "EVI"])).set("campania", campania, "anio", anio, "mes", mes))

def exportar(c0=2000, c1=2024):
    fcs = [tabla_mes(c, m) for c in range(c0, c1 + 1) for m in MESES]
    tarea = ee.batch.Export.table.toDrive(
        collection=ee.FeatureCollection(fcs).flatten(), description="panel_mensual",
        folder="tfm_panel", fileFormat="CSV",
        selectors=["in1", "campania", "anio", "mes", "lluvia", "humedad", "calor", "NDVI", "EVI"])
    tarea.start()
    return tarea
