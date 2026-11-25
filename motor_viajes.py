# motor_viajes.py
# Le meto los datos de una oferta de viaje y me dice si me conviene o no.
# No se conecta a la app de conductor, solo hace las cuentas.
#
# La funcion evaluar_viaje() es la misma que uso en el analisis
# (analisis/preparar_datos.py), asi el motor y los numeros del README
# salen de la misma cuenta.

# Lo minimo que quiero que me quede por cada km manejado, ya quitando
# la gasolina y contando el camino hasta el pasajero.
GANANCIA_MINIMA_POR_KM = 10.0  # pesos por km


def evaluar_viaje(tarifa, km_recogida, km_viaje, rendimiento, precio_litro):
    """Saca las cuentas de un viaje y regresa los resultados en un diccionario."""
    km_totales = km_recogida + km_viaje         # lo que manejo de verdad
    litros = km_totales / rendimiento           # litros que gasto
    costo_gasolina = litros * precio_litro      # lo que me cuesta esa gasolina
    ganancia = tarifa - costo_gasolina          # lo que me queda
    ganancia_por_km = ganancia / km_totales     # lo que me queda por km
    aceptar = ganancia_por_km >= GANANCIA_MINIMA_POR_KM
    return {
        "km_totales": km_totales,
        "costo_gasolina": costo_gasolina,
        "ganancia": ganancia,
        "ganancia_por_km": ganancia_por_km,
        "aceptar": aceptar,
    }


def pedir_numero(pregunta):
    """Pide un numero; si escribo otra cosa, me lo vuelve a pedir."""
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
