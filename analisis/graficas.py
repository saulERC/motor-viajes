# graficas.py
# Hace las 3 graficas que uso en el README (las mismas que armo en Power BI).
#   python analisis/graficas.py
# Necesita haber corrido antes: python analisis/preparar_datos.py

import os
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(RAIZ, "datos", "viajes.db")
IMG = os.path.join(RAIZ, "img")
os.makedirs(IMG, exist_ok=True)

AZUL = "#2b6cb0"
GRIS = "#a0aec0"
VERDE = "#2f855a"
ROJO = "#c53030"

con = sqlite3.connect(DB)


def consulta(sql):
    return con.execute(sql).fetchall()


def guardar(nombre):
    plt.tight_layout()
    plt.savefig(os.path.join(IMG, nombre), dpi=150)
    plt.close()


# 1. Ganancia por km segun el bloque del dia
filas = consulta("""
    SELECT franja_horaria, SUM(ganancia_neta) / SUM(km_totales), COUNT(*)
    FROM viajes WHERE aceptado = 'si'
    GROUP BY franja_horaria ORDER BY franja_horaria
""")
etiquetas = [f[0][3:] for f in filas]
valores = [f[1] for f in filas]
colores = [VERDE if v >= 10 else AZUL for v in valores]
fig, ax = plt.subplots(figsize=(8, 4.5))
barras = ax.bar(etiquetas, valores, color=colores)
ax.axhline(10, color=ROJO, linestyle="--", linewidth=1, label="Meta del motor: $10/km")
ax.legend(loc="upper left", fontsize=9, framealpha=1)
for b, v, f in zip(barras, valores, filas):
    ax.text(b.get_x() + b.get_width() / 2, v - 0.3, f"${v:.2f}\n({f[2]} viajes)", ha="center", va="top", fontsize=9, color="white")
ax.set_ylim(0, 12.5)
ax.set_ylabel("Ganancia neta por km ($)")
ax.set_title("La noche es el único bloque que pasa los $10/km")
ax.spines[["top", "right"]].set_visible(False)
guardar("1_ganancia_por_km_por_horario.png")


# 2. Ganancia por hora segun la zona donde recojo (zonas con 8+ viajes)
filas = consulta("""
    SELECT zona_origen, SUM(ganancia_neta) / (SUM(minutos_totales) / 60.0), COUNT(*)
    FROM viajes WHERE aceptado = 'si'
    GROUP BY zona_origen HAVING COUNT(*) >= 8
    ORDER BY 2
""")
zonas = [f[0] for f in filas]
valores = [f[1] for f in filas]
colores = [VERDE if z == "Aeropuerto" else AZUL for z in zonas]
fig, ax = plt.subplots(figsize=(8, 5.5))
barras = ax.barh(zonas, valores, color=colores)
for b, v in zip(barras, valores):
    ax.text(v + 2, b.get_y() + b.get_height() / 2, f"${v:.0f}", va="center", fontsize=8)
ax.set_xlim(0, 260)
ax.set_xlabel("Ganancia neta por hora manejando ($)")
ax.set_title("Saliendo del aeropuerto gano más por hora")
ax.spines[["top", "right"]].set_visible(False)
guardar("2_ganancia_por_hora_por_zona.png")


# 3. Que pasa con distintas reglas de minimo por km
reglas = [("Lo que hice", 0), ("Minimo $7/km", 7), ("Minimo $8/km", 8), ("Minimo $10/km", 10)]
totales, por_hora = [], []
for _, minimo in reglas:
    neto, horas = consulta(f"""
        SELECT SUM(ganancia_neta), SUM(minutos_totales) / 60.0
        FROM viajes WHERE aceptado = 'si' AND ganancia_por_km >= {minimo}
    """)[0]
    totales.append(neto)
    por_hora.append(neto / horas)

nombres = ["Lo que\nhice", "Mínimo\n$7/km", "Mínimo\n$8/km", "Mínimo\n$10/km"]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))
barras = ax1.bar(nombres, totales, color=GRIS)
for b, t in zip(barras, totales):
    ax1.text(b.get_x() + b.get_width() / 2, t + 300, f"${t:,.0f}", ha="center", fontsize=9)
ax1.set_ylim(0, 25000)
ax1.set_title("Ganancia neta total en 3 semanas", fontsize=11)
barras = ax2.bar(nombres, por_hora, color=[GRIS, AZUL, AZUL, VERDE])
for b, v in zip(barras, por_hora):
    ax2.text(b.get_x() + b.get_width() / 2, v + 3, f"${v:.0f}/h", ha="center", fontsize=9)
ax2.set_ylim(0, 270)
ax2.set_title("Ganancia por hora manejando", fontsize=11)
for ax in (ax1, ax2):
    ax.spines[["top", "right"]].set_visible(False)
fig.suptitle("Más exigente = más por hora, pero mucho menos dinero total", fontsize=12)
guardar("3_simulacion_reglas.png")

con.close()
print("Graficas guardadas en img/")
