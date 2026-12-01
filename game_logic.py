"""Reglas de DF2 (validación) y DF3 (fin de partida) de Space Waze."""

import random

NUM_POSICIONES = 5
TIEMPO_TURNO = 10


def crear_estado():
    return {
        "fase": "colocar", "turno": 1, "ronda": 1, "ganador": 0,
        "naves": {1: 0, 2: 0}, "disparos": {1: [], 2: []},
        "ultimo": None, "total_disparos": 0,
    }


def convertir_jugada(eleccion):
    if type(eleccion) is int:
        return eleccion
    if isinstance(eleccion, str) and eleccion in ("0", "1", "2", "3", "4", "5"):
        return int(eleccion)
    return -1


def validar_posicion(eleccion):
    if 1 <= convertir_jugada(eleccion) <= NUM_POSICIONES:
        return [True, ""]
    return [False, "Elige una columna del 1 al 5"]


def validar_seleccion(eleccion, disparos):
    valida, mensaje = validar_posicion(eleccion)
    if not valida:
        return [False, mensaje]
    if convertir_jugada(eleccion) in disparos:
        return [False, "Ya disparaste a esa columna"]
    return [True, ""]


def colocar_nave(estado, jugador, eleccion):
    if estado["fase"] != "colocar" or estado["naves"][jugador]:
        return [False, "Ya se colocó tu nave"]
    valida, mensaje = validar_posicion(eleccion)
    if not valida:
        return [False, mensaje]
    estado["naves"][jugador] = convertir_jugada(eleccion)
    if all(estado["naves"].values()):
        estado["fase"] = "disparo"
    return [True, ""]


def validar_disparo(estado, jugador, eleccion):
    if estado["fase"] != "disparo" or estado["turno"] != jugador:
        return [False, "Todavía no es tu turno"]
    if convertir_jugada(eleccion) == 0:
        return [True, ""]
    return validar_seleccion(eleccion, estado["disparos"][jugador])


def procesar_disparo(estado, jugador, eleccion):
    valido, mensaje = validar_disparo(estado, jugador, eleccion)
    if not valido:
        return [False, mensaje]

    rival = 3 - jugador
    columna = convertir_jugada(eleccion)
    acierto = columna != 0 and columna == estado["naves"][rival]
    if columna != 0:
        estado["disparos"][jugador].append(columna)
    estado["ultimo"] = {"jugador": jugador, "columna": columna, "acierto": acierto}
    estado["total_disparos"] += 1

    if acierto:
        estado["ganador"] = jugador
        estado["fase"] = "fin"
    else:
        estado["turno"] = rival
        if jugador == 2:
            estado["ronda"] += 1
    return [True, ""]


def vista_para(estado, jugador):
    rival = 3 - jugador
    fase = estado["fase"]
    ultimo = estado["ultimo"]
    return {
        "jugador": jugador, "fase": fase,
        "mi_turno": fase == "disparo" and estado["turno"] == jugador,
        "mi_nave": estado["naves"][jugador],
        "nave_rival": estado["naves"][rival] if fase == "fin" else 0,
        "ronda": estado["ronda"], "total_disparos": estado["total_disparos"],
        "ganador": estado["ganador"],
        "mis_disparos": estado["disparos"][jugador].copy(),
        "disparos_rival": estado["disparos"][rival].copy(),
        "ultimo": ultimo.copy() if ultimo is not None else None,
    }


def tiempo_restante(milisegundos):
    return max(0, TIEMPO_TURNO - milisegundos / 1000)


def turno_terminado(milisegundos):
    return tiempo_restante(milisegundos) == 0


def elegir_posicion_cpu():
    return random.randint(1, NUM_POSICIONES)


def elegir_disparo_cpu(estado, jugador):
    disparos = estado["disparos"][jugador]
    disponibles = [columna for columna in range(1, NUM_POSICIONES + 1) if columna not in disparos]
    return random.choice(disponibles) if disponibles else 0


def mensaje_final(ganador, jugador):
    return "¡Ganaste!" if ganador == jugador else "Perdiste"
