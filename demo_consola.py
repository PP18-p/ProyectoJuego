# demo_consola.py · Space Waze
# Demo jugable por consola para probar game_logic.py sin gráficos.
# El juego con gráficos (pygame) se abre con:  py juego.py
#
# Uso:
#     py demo_consola.py

import game_logic as g

SIMBOLOS = {
    g.V_AGUA: "~",
    g.V_NAVE: "N",
    g.V_IMPACTO: "X",
    g.V_FALLO: "o",
}


def dibujar(estado, jugador):
    """Texto con el tablero rival visto por 'jugador'."""
    texto = ""
    for valor in g.tablero_rival(estado, jugador):
        texto = texto + SIMBOLOS[valor] + " "
    return texto


def main():
    estado = g.crear_estado()
    print("SPACE WAZE - demo de consola")
    print("Espacios del 1 al 5.  ~ agua   o fallo   X impacto   N nave")
    print("Escribe 0 para perder el turno.\n")

    print("La CPU coloca su nave...")
    g.colocar_nave(estado, 2, g.elegir_posicion_cpu())
    while estado["fase"] == g.FASE_COLOCAR:
        texto = input("Jugador 1, coloca tu nave (1-5): ")
        resultado = g.colocar_nave(estado, 1, texto)
        print(resultado[1])

    while g.determinar_ganador(estado) == 0:
        jugador = estado["turno"]
        print("\nTablero rival: " + dibujar(estado, 1))
        print("Ronda " + str(estado["ronda"]) + " - turno del jugador " + str(jugador))

        if jugador == 1:
            texto = input("Tu disparo (1-5): ")
        else:
            texto = g.elegir_disparo_cpu(estado, jugador)
            print("La CPU dispara al espacio " + str(texto))

        resultado = g.procesar_disparo(estado, jugador, texto)
        print(resultado["mensaje"])

    print("\nTablero final: " + dibujar(estado, 1))
    print(g.mensaje_final(estado["ganador"], 1))


if __name__ == "__main__":
    main()