# Cómo armo el tablero en Power BI

El tablero tiene 3 gráficas, las mismas que están en el README. Lo armo en Power BI Desktop (Windows) con el archivo `viajes_powerbi.csv` de esta carpeta. Ese CSV ya trae calculadas la gasolina, la ganancia neta, la ganancia por km, por hora y el bloque del día, con la misma función del motor.

Todavía no subo el archivo `.pbix`. Esta guía es para que cualquiera lo pueda rehacer igual.

## 1. Cargar los datos

1. Inicio > Obtener datos > Texto o CSV > `powerbi/viajes_powerbi.csv`.
2. Le doy a **Transformar datos**. Como el CSV usa punto decimal, selecciono las columnas de números y uso *Cambiar tipo > Usar configuración regional > Número decimal, Inglés (Estados Unidos)*. Si no, Power BI en español lee `24.35` como `2435`.
3. Cerrar y aplicar. La tabla queda como `viajes_powerbi`.

## 2. Medidas (DAX)

Solo cuento los viajes que acepté. Sumo primero y divido al final, igual que en el SQL.

```DAX
Viajes Aceptados = CALCULATE ( COUNTROWS ( viajes_powerbi ), viajes_powerbi[aceptado] = "si" )

Ganancia Neta = CALCULATE ( SUM ( viajes_powerbi[ganancia_neta] ), viajes_powerbi[aceptado] = "si" )

Km Manejados = CALCULATE ( SUM ( viajes_powerbi[km_totales] ), viajes_powerbi[aceptado] = "si" )

Horas Manejando = CALCULATE ( SUM ( viajes_powerbi[minutos_totales] ), viajes_powerbi[aceptado] = "si" ) / 60

Ganancia por Km = DIVIDE ( [Ganancia Neta], [Km Manejados] )

Ganancia por Hora = DIVIDE ( [Ganancia Neta], [Horas Manejando] )

Tasa de Aceptacion = DIVIDE ( [Viajes Aceptados], COUNTROWS ( viajes_powerbi ) )
```

Para la simulación de reglas hago una tabla nueva (Modelado > Nueva tabla):

```DAX
Reglas =
DATATABLE (
    "Regla", STRING, "Minimo", DOUBLE,
    { { "Lo que hice", 0 }, { "Minimo $7/km", 7 }, { "Minimo $8/km", 8 }, { "Minimo $10/km", 10 } }
)
```

Y dos medidas que filtran según la regla:

```DAX
Ganancia con Regla =
VAR minimo = SELECTEDVALUE ( Reglas[Minimo] )
RETURN CALCULATE ( [Ganancia Neta], viajes_powerbi[ganancia_por_km] >= minimo )

Ganancia por Hora con Regla =
VAR minimo = SELECTEDVALUE ( Reglas[Minimo] )
RETURN CALCULATE ( [Ganancia por Hora], viajes_powerbi[ganancia_por_km] >= minimo )
```

En la tabla `Reglas` ordeno la columna `Regla` por `Minimo` (Herramientas de columnas > Ordenar por columna) para que salgan en orden.

## 3. Las 3 gráficas

1. **Ganancia por km según la hora.** Gráfico de columnas. Eje X: `franja_horaria`. Valor: `[Ganancia por Km]`. Le agrego una línea constante en 10 (panel Análisis > Línea constante) para ver qué bloque pasa la meta del motor.
2. **Ganancia por hora según la zona.** Gráfico de barras. Eje Y: `zona_origen`. Valor: `[Ganancia por Hora]`. Filtro del visual: `[Viajes Aceptados]` mayor o igual a 8, para no sacar conclusiones con zonas de 3 viajes. Orden de mayor a menor.
3. **Qué pasa con cada regla.** Gráfico combinado de columnas y líneas. Eje X: `Reglas[Regla]`. Columnas: `[Ganancia con Regla]`. Línea (eje secundario): `[Ganancia por Hora con Regla]`.

Arriba pongo 4 tarjetas: `[Ganancia Neta]`, `[Viajes Aceptados]`, `[Ganancia por Hora]` y `[Tasa de Aceptacion]`. Y segmentadores por `dia` y `zona_origen`.

## Números para revisar que quedó bien

Si todo está bien cargado, sin filtros debe dar: 294 viajes aceptados, $21,715 de ganancia neta, $9.07 por km, $193.5 por hora y 60.5% de aceptación.
