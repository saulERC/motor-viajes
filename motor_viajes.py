# motor_viajes.py
# Version 1: tu metes los datos del viaje a mano y el motor te dice si conviene.
# No toca la app de conductor. Solo hace cuentas.

# --- Umbral ajustable ---
# Cuanto quieres ganar, como minimo, por cada kilometro que manejas
# (contando el camino hasta el pasajero). Cambia este numero a tu gusto.
GANANCIA_MINIMA_POR_KM = 5.0  # pesos por km


def evaluar_viaje(tarifa, km_recogida, km_viaje, rendimiento, precio_litro):
    """Hace las cuentas de un viaje y regresa un diccionario con los resultados."""
    km_totales = km_recogida + km_viaje
    litros = km_totales / rendimiento          # cuantos litros gastas
    costo_gasolina = litros * precio_litro      # cuanto te cuesta esa gasolina
    ganancia = tarifa - costo_gasolina          # lo que te queda
    ganancia_por_km = ganancia / km_totales     # lo que te queda por cada km
    aceptar = ganancia_por_km >= GANANCIA_MINIMA_POR_KM
    return {
        "km_totales": km_totales,
        "costo_gasolina": costo_gasolina,
        "ganancia": ganancia,
        "ganancia_por_km": ganancia_por_km,
        "aceptar": aceptar,
    }


def pedir_numero(pregunta):
    """Pregunta un numero y vuelve a preguntar si escribes algo que no es numero."""
    while True:
        texto = input(pregunta)
        try:
            return float(texto)
        except ValueError:
            print("Escribe solo el numero, por ejemplo 85 o 3.5")


def main():
    print("=== Motor de viajes ===")
    tarifa = pedir_numero("Tarifa que ofrece la app ($): ")
    km_recogida = pedir_numero("Km hasta recoger al pasajero: ")
    km_viaje = pedir_numero("Km del viaje: ")
    rendimiento = pedir_numero("Rendimiento de tu carro (km por litro): ")
    precio_litro = pedir_numero("Precio del litro de gasolina ($): ")

    r = evaluar_viaje(tarifa, km_recogida, km_viaje, rendimiento, precio_litro)

    print()
    print(f"Km totales:        {r['km_totales']:.1f}")
    print(f"Gasolina:          ${r['costo_gasolina']:.2f}")
    print(f"Te queda:          ${r['ganancia']:.2f}")
    print(f"Te queda por km:   ${r['ganancia_por_km']:.2f} (minimo: ${GANANCIA_MINIMA_POR_KM:.2f})")
    if r["aceptar"]:
        print("Recomendacion: SI, acepta el viaje")
    else:
        print("Recomendacion: NO, mejor dejalo pasar")


if __name__ == "__main__":
    main()
