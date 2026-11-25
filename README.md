# Motor de viajes: ¿me conviene aceptar este viaje?

Manejo con apps de conductor en Mérida y siempre tengo la misma duda: ¿acepto esta oferta o la dejo pasar? Hice este proyecto para contestarla con números y no al tanteo.

**En un minuto:**

- **El problema:** la app te enseña la tarifa, pero no lo que te queda después de la gasolina ni cuánto ganas por km o por hora.
- **Lo que hice:** un motor en Python que me dice SÍ o NO a cada oferta, y un análisis de 3 semanas de viajes (486 ofertas) con 11 preguntas de negocio en SQL y un tablero de 3 gráficas.
- **Herramientas:** Python, SQL (SQLite), matplotlib y Power BI.
- **Lo que encontré:**
  - Los viajes que salen o llegan al aeropuerto me dejan **33% más por hora** que los demás ($232 contra $174).
  - Si solo acepto viajes de **$10/km o más**, gano **23% más por hora manejada**, pero me quedo con **solo el 35% del dinero**, porque casi ningún viaje pasa esa regla.
  - Con una regla de **$8/km** gano **8% más por hora** y conservo el **73%** de la ganancia.

> **Importante:** los datos son **simulados**. Los generé con un script (`datos/generar_viajes.py`) para armar y probar el análisis mientras junto mis viajes reales. Los números sirven para enseñar el método, no son mis ganancias reales.

---

## Qué hay en el proyecto

```
motor_viajes.py              el motor: le doy una oferta y me dice SÍ o NO
datos/
  generar_viajes.py          genera los viajes simulados (siempre salen iguales)
  viajes_ficticios_merida_3_semanas.csv
analisis/
  preparar_datos.py          le saca las cuentas a cada viaje con el mismo cálculo del motor
  graficas.py                hace las 3 gráficas
sql/
  preguntas_negocio.sql      las 11 preguntas de negocio
powerbi/
  viajes_powerbi.csv         los datos ya calculados para Power BI
  GUIA_TABLERO.md            cómo armo el tablero, con las medidas DAX
img/                         las gráficas
```

El motor y el análisis usan **la misma función** (`evaluar_viaje`). Así la regla que uso para decidir en la calle es la misma que mido en los datos.

## Cómo lo calculo

- **Ganancia neta** = tarifa − gasolina.
- **Gasolina** = (km de recogida + km del viaje) ÷ 13 km/L × precio del litro.
- **Ganancia por km** = ganancia neta ÷ todos los km que manejo, contando el camino hasta el pasajero.
- **Ganancia por hora** = ganancia neta ÷ horas manejando (ir por el pasajero + el viaje). No cuenta el tiempo esperando entre viajes.

**Supuestos que puse yo** (los cambio cuando tenga mis datos reales):

- El carro rinde **13 km por litro**. Todavía no lo he medido.
- Ir por el pasajero toma **2.5 minutos por km** (unos 24 km/h en ciudad).
- La gasolina va de $24.10 a $24.60 por litro, según el día.

## Cómo correrlo

Necesito Python 3.

```bash
# 1. El motor solo (te pide los datos de la oferta)
python motor_viajes.py

# 2. El análisis
pip install -r requirements.txt
python analisis/preparar_datos.py      # crea datos/viajes.db y powerbi/viajes_powerbi.csv
python analisis/graficas.py            # crea las gráficas en img/
sqlite3 -header -column datos/viajes.db < sql/preguntas_negocio.sql
```

Ejemplo del motor: una oferta de $100, con 1 km para recoger y 8 km de viaje, me deja $9.23 por km después de la gasolina. Como mi mínimo es $10, me dice que NO.

## Las preguntas que contesté con SQL

Están en `sql/preguntas_negocio.sql`, cada una con su comentario:

1. ¿Cómo me fue en general? (ofertas, aceptados, ganancia)
2. ¿A qué hora gano más por km?
3. Lo mismo, pero por bloque del día
4. ¿En qué zonas gano más?
5. ¿A qué zonas no debería ir según la hora?
6. ¿Qué días me conviene más trabajar?
7. ¿Me cuesta ir lejos por el pasajero?
8. ¿Valen la pena los viajes del aeropuerto?
9. ¿Cuánto acepto según la zona?
10. ¿Qué pasa si solo acepto viajes de $10/km o más?
11. Las ofertas que rechacé, ¿hubieran pasado la regla de $10/km?

## El tablero

El tablero de Power BI tiene estas 3 gráficas. La guía para armarlo, con las medidas DAX, está en [`powerbi/GUIA_TABLERO.md`](powerbi/GUIA_TABLERO.md). Las imágenes de aquí las saqué con Python, con los mismos datos.

**1. ¿A qué hora gano más por km?**

![Ganancia por km por horario](img/1_ganancia_por_km_por_horario.png)

**2. ¿En qué zona gano más por hora?**

![Ganancia por hora por zona](img/2_ganancia_por_hora_por_zona.png)

**3. ¿Qué pasa si soy más exigente?**

![Simulación de reglas](img/3_simulacion_reglas.png)

## Lo que encontré

En las 3 semanas simuladas acepté 294 de 486 ofertas (60.5%). Cobré $26,200, gasté $4,485 de gasolina y me quedaron **$21,715**, o sea **$9.07 por km** y **$193.50 por hora manejando**.

1. **El aeropuerto es lo que más me deja.** Los 103 viajes que salen o llegan ahí me dejaron $10.63 por km y $232 por hora. Los demás, $8.26 por km y $174 por hora. Son **33% más por hora**.
2. **La regla de $10/km es demasiado exigente.** Solo 97 de mis 294 viajes la pasan. Si solo hubiera aceptado esos, ganaría **$239 por hora en vez de $194 (+23%)**, pero en total me quedarían **$7,633 en vez de $21,715**. Para que valga la pena, tendría que llenar esas horas libres con viajes buenos, y de las 192 ofertas que rechacé solo 2 pasaban la regla.
3. **Con $8/km sale más equilibrado.** Gano **$209 por hora (+8%)**, conservo $15,869 (el 73%) y manejo 817 km menos en las 3 semanas.
4. **La noche paga mejor.** Después de las 6 pm saco $10.34 por km. Es el único bloque arriba de $10. A media mañana (de 10 am a 1 pm) saco $8.58, el más bajo.
5. **Ir lejos por el pasajero me cuesta.** Con recogidas de menos de 1 km gano $217 por hora. Entre 2 y 3 km bajo a $178, o sea **22% menos**.
6. **Zonas que evitaría según la hora:** Temozón Norte en la tarde ($7.04 por km), y Altabrisa y el Centro a media mañana ($7.26 y $7.28 por km).

**Qué haría con esto:** en vez de rechazar todo lo que no llegue a $10/km, aceptaría desde $8/km, buscaría viajes al aeropuerto y trabajaría más en la noche.

## Lo que sigue

- Registrar mis viajes reales unas semanas y volver a correr todo con esos datos.
- Medir cuántos km por litro hace mi carro de verdad.
- Contar también el tiempo esperando entre viajes, para sacar la ganancia por hora de todo el turno.
- Subir el archivo `.pbix` del tablero.
- Más adelante, una app en Android que lea la oferta en la pantalla y me enseñe SÍ o NO sin tocar la app de conductor.

---

Saúl Emmanuel Ramírez Canché · Mérida, Yucatán
