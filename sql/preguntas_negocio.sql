-- preguntas_negocio.sql
-- Preguntas que me hago como conductor y la consulta que las contesta.
-- Base: datos/viajes.db (la crea analisis/preparar_datos.py), tabla "viajes".
-- Ojo: los datos son SIMULADOS (3 semanas, 486 ofertas), no son viajes reales.
--
-- Como mido las cosas:
--   ganancia_neta  = tarifa - gasolina (carro de 13 km/L, supuesto)
--   ganancia/km    = ganancia_neta / (km de recogida + km del viaje)
--   ganancia/hora  = ganancia_neta / horas manejando (recogida + viaje).
--                    No cuenta el tiempo esperando entre viajes.
-- Siempre sumo primero y divido al final, para que los viajes largos pesen lo que deben.
--
-- Para correrlo:  sqlite3 -header -column datos/viajes.db < sql/preguntas_negocio.sql


-- 1. Como me fue en general en las 3 semanas?
SELECT
    COUNT(*)                                             AS ofertas,
    SUM(aceptado = 'si')                                 AS aceptados,
    ROUND(100.0 * SUM(aceptado = 'si') / COUNT(*), 1)    AS tasa_aceptacion_pct,
    ROUND(SUM(CASE WHEN aceptado = 'si' THEN tarifa END))        AS cobrado,
    ROUND(SUM(CASE WHEN aceptado = 'si' THEN costo_gasolina END)) AS gasolina,
    ROUND(SUM(CASE WHEN aceptado = 'si' THEN ganancia_neta END))  AS ganancia_neta
FROM viajes;


-- 2. A que hora gano mas dinero por kilometro?
SELECT
    hora_num                                                AS hora,
    COUNT(*)                                                AS viajes,
    ROUND(SUM(ganancia_neta) / SUM(km_totales), 2)          AS ganancia_por_km,
    ROUND(SUM(ganancia_neta) / (SUM(minutos_totales) / 60.0), 1) AS ganancia_por_hora
FROM viajes
WHERE aceptado = 'si'
GROUP BY hora_num
ORDER BY hora_num;


-- 3. Lo mismo pero por bloque del dia (mas facil de leer)
SELECT
    franja_horaria,
    COUNT(*)                                                AS viajes,
    ROUND(SUM(ganancia_neta) / SUM(km_totales), 2)          AS ganancia_por_km,
    ROUND(SUM(ganancia_neta) / (SUM(minutos_totales) / 60.0), 1) AS ganancia_por_hora
FROM viajes
WHERE aceptado = 'si'
GROUP BY franja_horaria
ORDER BY franja_horaria;


-- 4. Donde gano mas? Zonas de salida, de mejor a peor (solo zonas con 8 viajes o mas)
SELECT
    zona_origen,
    COUNT(*)                                                AS viajes,
    ROUND(SUM(ganancia_neta) / SUM(km_totales), 2)          AS ganancia_por_km,
    ROUND(SUM(ganancia_neta) / (SUM(minutos_totales) / 60.0), 1) AS ganancia_por_hora
FROM viajes
WHERE aceptado = 'si'
GROUP BY zona_origen
HAVING COUNT(*) >= 8
ORDER BY ganancia_por_km DESC;


-- 5. A que zonas no deberia ir segun la hora?
--    Zona + bloque del dia con al menos 4 viajes y menos de $8 por km.
SELECT
    zona_origen,
    franja_horaria,
    COUNT(*)                                                AS viajes,
    ROUND(SUM(ganancia_neta) / SUM(km_totales), 2)          AS ganancia_por_km,
    ROUND(SUM(ganancia_neta) / (SUM(minutos_totales) / 60.0), 1) AS ganancia_por_hora
FROM viajes
WHERE aceptado = 'si'
GROUP BY zona_origen, franja_horaria
HAVING COUNT(*) >= 4 AND SUM(ganancia_neta) / SUM(km_totales) < 8
ORDER BY ganancia_por_km;


-- 6. Que dias me conviene mas trabajar?
SELECT
    dia,
    COUNT(*)                                                AS viajes,
    ROUND(SUM(ganancia_neta))                               AS ganancia_neta,
    ROUND(SUM(ganancia_neta) / SUM(km_totales), 2)          AS ganancia_por_km,
    ROUND(SUM(ganancia_neta) / (SUM(minutos_totales) / 60.0), 1) AS ganancia_por_hora
FROM viajes
WHERE aceptado = 'si'
GROUP BY dia
ORDER BY ganancia_por_hora DESC;


-- 7. Me cuesta ir lejos por el pasajero?
SELECT
    CASE
        WHEN km_recogida < 1   THEN '1. menos de 1 km'
        WHEN km_recogida < 2   THEN '2. 1 a 2 km'
        WHEN km_recogida < 3   THEN '3. 2 a 3 km'
        ELSE                        '4. 3 km o mas'
    END                                                     AS recogida,
    COUNT(*)                                                AS viajes,
    ROUND(SUM(ganancia_neta) / SUM(km_totales), 2)          AS ganancia_por_km,
    ROUND(SUM(ganancia_neta) / (SUM(minutos_totales) / 60.0), 1) AS ganancia_por_hora
FROM viajes
WHERE aceptado = 'si'
GROUP BY recogida
ORDER BY recogida;


-- 8. Valen la pena los viajes al aeropuerto o desde el aeropuerto?
SELECT
    es_aeropuerto,
    COUNT(*)                                                AS viajes,
    ROUND(AVG(tarifa))                                      AS tarifa_promedio,
    ROUND(SUM(ganancia_neta) / SUM(km_totales), 2)          AS ganancia_por_km,
    ROUND(SUM(ganancia_neta) / (SUM(minutos_totales) / 60.0), 1) AS ganancia_por_hora
FROM viajes
WHERE aceptado = 'si'
GROUP BY es_aeropuerto;


-- 9. Que tanto acepto segun la zona? (todas las ofertas)
SELECT
    zona_origen,
    COUNT(*)                                                AS ofertas,
    SUM(aceptado = 'si')                                    AS aceptados,
    ROUND(100.0 * SUM(aceptado = 'si') / COUNT(*), 1)       AS tasa_aceptacion_pct
FROM viajes
GROUP BY zona_origen
ORDER BY tasa_aceptacion_pct;


-- 10. Que pasa si solo acepto viajes que dejan $10/km o mas? (la regla del motor)
--     Comparo contra lo que hice y contra reglas mas suaves de $8 y $7.
WITH reglas(regla, minimo) AS (
    VALUES ('lo que hice', 0), ('minimo $7/km', 7), ('minimo $8/km', 8), ('minimo $10/km', 10)
)
SELECT
    r.regla,
    COUNT(v.id)                                                     AS viajes,
    ROUND(SUM(v.ganancia_neta))                                     AS ganancia_neta,
    ROUND(SUM(v.minutos_totales) / 60.0, 1)                         AS horas_manejando,
    ROUND(SUM(v.km_totales))                                        AS km,
    ROUND(SUM(v.ganancia_neta) / (SUM(v.minutos_totales) / 60.0), 1) AS ganancia_por_hora,
    ROUND(SUM(v.ganancia_neta) / SUM(v.km_totales), 2)              AS ganancia_por_km
FROM reglas r
JOIN viajes v
  ON v.aceptado = 'si' AND v.ganancia_por_km >= r.minimo
GROUP BY r.regla, r.minimo
ORDER BY r.minimo;


-- 11. Las ofertas que rechace: hubieran pasado la regla de $10/km?
SELECT
    pasa_regla_motor,
    COUNT(*)                                       AS ofertas_rechazadas,
    ROUND(AVG(ganancia_por_km), 2)                 AS ganancia_por_km_promedio
FROM viajes
WHERE aceptado = 'no'
GROUP BY pasa_regla_motor;
