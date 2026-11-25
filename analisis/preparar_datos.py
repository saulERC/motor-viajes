# preparar_datos.py
# Toma el CSV de viajes, le saca las cuentas con la MISMA funcion del motor
# (evaluar_viaje en motor_viajes.py) y deja todo listo para SQL y Power BI.
#
# Correr desde la carpeta principal del proyecto:
#   python analisis/preparar_datos.py
#
# Genera:
#   datos/viajes.db                -> base SQLite con la tabla "viajes"
#   powerbi/viajes_powerbi.csv     -> el mismo dato, listo para abrir en Power BI

import csv
import os
import sqlite3
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from motor_viajes import evaluar_viaje, GANANCIA_MINIMA_POR_KM  # noqa: E402

# Supuestos (no los medi, los puse yo; cambialos si tienes el dato real)
RENDIMIENTO_KM_POR_LITRO = 13.0   # cuantos km hace el carro por litro
MINUTOS_POR_KM_RECOGIDA = 2.5     # ir por el pasajero en ciudad, ~24 km/h

ENTRADA = os.path.join(RAIZ, "datos", "viajes_ficticios_merida_3_semanas.csv")
SALIDA_DB = os.path.join(RAIZ, "datos", "viajes.db")
SALIDA_CSV = os.path.join(RAIZ, "powerbi", "viajes_powerbi.csv")


def franja(hora):
    """Agrupo las horas en bloques para que se lea mas facil."""
    if hora < 10:
        return "1. Mañana (7-9)"
    if hora < 13:
        return "2. Media mañana (10-12)"
    if hora < 15:
        return "3. Mediodía (13-14)"
    if hora < 18:
        return "4. Tarde (15-17)"
    return "5. Noche (18-21)"


def main():
    filas = []
    with open(ENTRADA, encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f), start=1):
            tarifa = float(r["tarifa"])
            km_rec = float(r["km_recogida"])
            km_via = float(r["km_viaje"])
            precio = float(r["precio_gasolina"])
            res = evaluar_viaje(tarifa, km_rec, km_via, RENDIMIENTO_KM_POR_LITRO, precio)

            hora = int(r["hora"][:2])
            min_rec = km_rec * MINUTOS_POR_KM_RECOGIDA
            min_tot = int(r["minutos"]) + min_rec
            filas.append({
                "id": i,
                "fecha": r["fecha"],
                "dia": r["dia"],
                "hora": r["hora"],
                "hora_num": hora,
                "franja_horaria": franja(hora),
                "zona_origen": r["zona_origen"],
                "zona_destino": r["zona_destino"],
                "tarifa": tarifa,
                "km_recogida": km_rec,
                "km_viaje": km_via,
                "km_totales": round(res["km_totales"], 2),
                "minutos_viaje": int(r["minutos"]),
                "minutos_recogida": round(min_rec, 2),
                "minutos_totales": round(min_tot, 2),
                "aceptado": r["aceptado"],
                "calif_pasajero": float(r["calif_pasajero"]),
                "precio_gasolina": precio,
                "costo_gasolina": round(res["costo_gasolina"], 2),
                "ganancia_neta": round(res["ganancia"], 2),
                "ganancia_por_km": round(res["ganancia_por_km"], 2),
                "ganancia_por_hora": round(res["ganancia"] / (min_tot / 60), 2),
                "pasa_regla_motor": "si" if res["aceptar"] else "no",
                "es_aeropuerto": "si" if "Aeropuerto" in (r["zona_origen"], r["zona_destino"]) else "no",
                "notas": r["notas"],
            })

    columnas = list(filas[0].keys())

    os.makedirs(os.path.dirname(SALIDA_CSV), exist_ok=True)
    with open(SALIDA_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columnas)
        w.writeheader()
        w.writerows(filas)

    if os.path.exists(SALIDA_DB):
        os.remove(SALIDA_DB)
    con = sqlite3.connect(SALIDA_DB)
    tipos = {k: ("REAL" if isinstance(v, float) else "INTEGER" if isinstance(v, int) else "TEXT")
             for k, v in filas[0].items()}
    con.execute("CREATE TABLE viajes (" + ", ".join(f"{c} {tipos[c]}" for c in columnas) + ")")
    con.executemany("INSERT INTO viajes VALUES (" + ",".join("?" * len(columnas)) + ")",
                    [tuple(f[c] for c in columnas) for f in filas])
    con.commit()
    con.close()

    print(f"{len(filas)} ofertas procesadas (regla del motor: ${GANANCIA_MINIMA_POR_KM:.0f}/km)")
    print("Listo:", os.path.relpath(SALIDA_DB, RAIZ), "y", os.path.relpath(SALIDA_CSV, RAIZ))


if __name__ == "__main__":
    main()
