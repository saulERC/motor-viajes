# Genera 3 semanas de viajes FICTICIOS en Merida para practicar SQL y Power BI.
import csv, os, random, datetime as dt

random.seed(2026)

DIAS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]

# zona: (peso de demanda, km tipico al centro, tipo)
ZONAS = {
    "Centro": (14, 0, "centro"),
    "Paseo de Montejo": (8, 2, "centro"),
    "Garcia Gineres": (6, 3, "residencial"),
    "Itzimna": (5, 4, "residencial"),
    "Altabrisa": (9, 8, "comercial"),
    "Temozon Norte": (7, 11, "comercial"),
    "Francisco de Montejo": (5, 9, "residencial"),
    "Chuburna": (4, 6, "residencial"),
    "Las Americas": (5, 12, "periferia"),
    "Caucel": (5, 11, "periferia"),
    "Juan Pablo II": (4, 9, "periferia"),
    "Pacabtun": (4, 6, "residencial"),
    "Fracc. del Parque": (3, 7, "residencial"),
    "Kanasin": (3, 8, "periferia"),
    "Cholul": (3, 13, "periferia"),
    "Aeropuerto": (3, 7, "aeropuerto"),
    "Plaza Altabrisa": (4, 8, "comercial"),
}
nombres = list(ZONAS)
pesos = [ZONAS[z][0] for z in nombres]


def demanda(hora, dia):
    """Multiplicador de tarifa (dinamica) segun hora y dia."""
    m = 1.0
    if 7 <= hora < 9 or 13 <= hora < 15:
        m = 1.15
    if 18 <= hora < 21:
        m = 1.25
    if dia in ("viernes", "sabado") and hora >= 20:
        m = 1.4
    if 10 <= hora < 12 or 15 <= hora < 17:
        m = 0.95
    return m * random.uniform(0.92, 1.1)


def distancia(a, b):
    if a == b:
        return round(random.uniform(1.5, 4), 1)
    da, db = ZONAS[a][1], ZONAS[b][1]
    base = abs(da - db) + min(da, db) * random.uniform(0.3, 0.8)
    return round(max(2.0, base * random.uniform(0.85, 1.2)), 1)


inicio = dt.date(2026, 11, 2)  # lunes
filas = []
for d in range(21):
    fecha = inicio + dt.timedelta(days=d)
    dia = DIAS[fecha.weekday()]
    # turno de 10 horas: entre semana de dia, fin de semana mas tarde
    hora_ini = random.choice([7, 8, 9]) if dia not in ("viernes", "sabado") else random.choice([11, 12])
    if dia == "domingo":
        hora_ini = random.choice([9, 10])
    objetivo = random.randint(10, 22)
    if dia in ("viernes", "sabado"):
        objetivo = random.randint(16, 22)
    if dia == "domingo":
        objetivo = random.randint(10, 15)
    precio_gas = round(random.uniform(24.10, 24.60), 2)
    t = dt.datetime.combine(fecha, dt.time(hora_ini, random.randint(0, 20)))
    fin = dt.datetime.combine(fecha, dt.time(hora_ini)) + dt.timedelta(hours=10)
    hechos = 0
    origen = random.choices(nombres, pesos)[0]
    while t < fin and hechos < objetivo:
        destino = random.choices(nombres, pesos)[0]
        if random.random() < 0.12:
            destino = "Aeropuerto" if origen != "Aeropuerto" else "Centro"
        km_viaje = distancia(origen, destino)
        km_rec = round(random.uniform(0.4, 3.5), 1)
        tarifa = (28 + km_viaje * 7.2) * demanda(t.hour, dia)
        if destino == "Aeropuerto" or origen == "Aeropuerto":
            tarifa += 25
        tarifa = round(tarifa)
        velocidad = 22 if t.hour in (7, 8, 13, 14, 18, 19, 20) else 30
        minutos = max(6, round((km_viaje / velocidad) * 60 + random.uniform(2, 6)))
        # decide aceptar: rechaza recogidas largas con tarifa baja
        neto_km = (tarifa - (km_rec + km_viaje) / 13 * precio_gas) / (km_rec + km_viaje)
        aceptado = "si" if (neto_km >= 7.5 or random.random() < 0.25) and km_rec < 3.2 else "no"
        calif = round(min(5.0, random.gauss(4.82, 0.12)), 2)
        notas = ""
        if aceptado == "si" and random.random() < 0.08:
            notas = random.choice(["propina $20", "propina $30", "trafico pesado", "espera 5 min", "lluvia"])
        if aceptado == "no":
            notas = random.choice(["recogida lejos", "tarifa baja", "zona lejana sin regreso", ""])
        filas.append([fecha.isoformat(), dia, t.strftime("%H:%M"), origen, destino, tarifa,
                      km_rec, km_viaje, minutos, aceptado, calif, precio_gas, notas])
        if aceptado == "si":
            hechos += 1
            t += dt.timedelta(minutes=minutos + km_rec * 2.5 + random.randint(3, 25))
            origen = destino
        else:
            t += dt.timedelta(minutes=random.randint(1, 4))

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "viajes_ficticios_merida_3_semanas.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["fecha", "dia", "hora", "zona_origen", "zona_destino", "tarifa", "km_recogida", "km_viaje",
                "minutos", "aceptado", "calif_pasajero", "precio_gasolina", "notas"])
    w.writerows(filas)

acept = [r for r in filas if r[9] == "si"]
porfecha = {}
for r in acept:
    porfecha[r[0]] = porfecha.get(r[0], 0) + 1
print(len(filas), "ofertas,", len(acept), "aceptados")
print("viajes por dia min/max:", min(porfecha.values()), max(porfecha.values()))
print("ingreso total:", sum(r[5] for r in acept))
