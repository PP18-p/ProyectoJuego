# game_logic.py · Space Waze (Equipo Nova)
# Reglas del juego en funciones. Aquí no hay input() ni print():
# cada función recibe datos y devuelve resultados.
#
# El estado de la partida es un diccionario:
#   "fase"            "colocar", "disparo" o "fin"
#   "turno"           1 o 2 (a quién le toca disparar)
#   "ronda"           número de ronda
#   "ganador"         0 mientras se juega, 1 o 2 al terminar
#   "naves"           [columna nave jugador 1, columna nave jugador 2] (0 = sin colocar)
#   "disparos"        [[columnas del jugador 1], [columnas del jugador 2]]
#   "ultimo"          None o {"jugador", "columna", "acierto"} del último disparo
#   "total_disparos"  cuántos disparos hubo (también cuenta los turnos perdidos)

import random

NUM_POSICIONES = 5
TIEMPO_TURNO = 10          # segundos por turno

FASE_COLOCAR = "colocar"
FASE_DISPARO = "disparo"
FASE_FIN = "fin"

# Valores de tablero_rival() (los usa la demo de consola)
V_AGUA = 0
V_NAVE = 1
V_IMPACTO = 2
V_FALLO = 3


# ---------------- DF1: estado de la partida ----------------

def crear_estado():
    return {
        "fase": FASE_COLOCAR,
        "turno": 1,
        "ronda": 1,
        "ganador": 0,
        "naves": [0, 0],
        "disparos": [[], []],
        "ultimo": None,
        "total_disparos": 0,
    }


def rival(jugador):
    if jugador == 1:
        return 2
    else:
        return 1


# ---------------- DF2: validación de la jugada ----------------

def convertir_jugada(valor):
    # True y False también son números para Python, por eso van primero.
    if valor is True or valor is False:
        return 0
    if type(valor) == int:
        return valor
    if type(valor) == str:
        texto = valor.strip()
        if texto.isdigit():
            return int(texto)
    return 0


def es_turno_perdido(valor):
    # El 0 (o None) significa que se acabó el tiempo sin elegir columna.
    return valor is None or valor == 0 or valor == "0"


def validar_posicion(valor):
    # Para el mensaje: los textos van entre comillas y los números no.
    if type(valor) == str:
        texto = "'" + valor + "'"
    else:
        texto = str(valor)

    numero = convertir_jugada(valor)

    if numero == 0:
        return [False, texto + " no es válido: escribe un número del 1 al 5"]
    if numero < 1 or numero > NUM_POSICIONES:
        return [False, texto + " está fuera de rango: escribe un número del 1 al 5"]
    return [True, "Posición " + str(numero) + " válida."]


def validar_seleccion(valor, usadas):
    resultado = validar_posicion(valor)
    if resultado[0] == False:
        return resultado

    numero = convertir_jugada(valor)
    if numero in usadas:
        return [False, "La columna " + str(numero) + " ya fue usada."]
    return [True, "Columna " + str(numero) + " disponible."]


def validar_disparo(estado, jugador, valor):
    if estado["fase"] == FASE_FIN:
        return [False, "La partida ya terminó."]
    if estado["fase"] != FASE_DISPARO:
        return [False, "Todavía no empieza la fase de disparo."]
    if estado["turno"] != jugador:
        return [False, "No es tu turno."]
    return validar_seleccion(valor, estado["disparos"][jugador - 1])


# ---------------- Acciones (sirven igual para el jugador 1 y el 2) ----------------

def colocar_nave(estado, jugador, valor):
    if estado["fase"] != FASE_COLOCAR:
        return [False, "Las naves ya están colocadas."]

    # Solo se valida formato y rango: cada jugador tiene su propia zona,
    # así que las dos naves pueden estar en la misma columna. Si se
    # comparara con la nave del rival, el mensaje revelaría dónde está.
    resultado = validar_posicion(valor)
    if resultado[0] == False:
        return resultado

    columna = convertir_jugada(valor)
    estado["naves"][jugador - 1] = columna

    if estado["naves"][0] != 0 and estado["naves"][1] != 0:
        estado["fase"] = FASE_DISPARO
        estado["turno"] = 1
        estado["ronda"] = 1

    return [True, "Nave colocada en la columna " + str(columna) + "."]


def procesar_disparo(estado, jugador, valor):
    # Devuelve {"valido", "columna", "acierto", "mensaje"}.
    if estado["fase"] == FASE_FIN:
        return {"valido": False, "columna": 0, "acierto": False, "mensaje": "La partida ya terminó."}
    if estado["fase"] != FASE_DISPARO:
        return {"valido": False, "columna": 0, "acierto": False,
                "mensaje": "Todavía no empieza la fase de disparo."}
    if estado["turno"] != jugador:
        return {"valido": False, "columna": 0, "acierto": False, "mensaje": "No es tu turno."}

    # Se acabó el tiempo: pierde el turno.
    if es_turno_perdido(valor):
        estado["ultimo"] = {"jugador": jugador, "columna": 0, "acierto": False}
        estado["total_disparos"] = estado["total_disparos"] + 1
        avanzar_turno(estado)
        return {"valido": True, "columna": 0, "acierto": False,
                "mensaje": "Tiempo agotado: pierdes el turno."}

    resultado = validar_disparo(estado, jugador, valor)
    if resultado[0] == False:
        return {"valido": False, "columna": 0, "acierto": False, "mensaje": resultado[1]}

    columna = convertir_jugada(valor)
    estado["disparos"][jugador - 1].append(columna)

    acierto = False
    if columna == estado["naves"][rival(jugador) - 1]:
        acierto = True

    estado["ultimo"] = {"jugador": jugador, "columna": columna, "acierto": acierto}
    estado["total_disparos"] = estado["total_disparos"] + 1

    if acierto:
        estado["ganador"] = jugador
        estado["fase"] = FASE_FIN
    else:
        avanzar_turno(estado)

    return {"valido": True, "columna": columna, "acierto": acierto,
            "mensaje": describir_disparo(acierto, columna)}


def avanzar_turno(estado):
    if estado["turno"] == 1:
        estado["turno"] = 2
    else:
        estado["turno"] = 1
        estado["ronda"] = estado["ronda"] + 1


# ---------------- DF3: fin de la partida ----------------

def determinar_ganador(estado):
    if estado["ganador"] == 1 or estado["ganador"] == 2:
        return estado["ganador"]
    else:
        return 0


def describir_disparo(acierto, columna):
    if acierto:
        return "Impacto en la columna " + str(columna) + "."
    else:
        return "Fallo en la columna " + str(columna) + "."


def mensaje_final(ganador, jugador):
    # Texto final visto por 'jugador'. No hay empate: siempre gana 1 o 2.
    if ganador == jugador:
        return "¡GANASTE!"
    return "PERDISTE"


# ---------------- Tiempo del turno ----------------

def tiempo_restante(ms):
    # ms = milisegundos que lleva el turno. Devuelve segundos (nunca negativo).
    restante = TIEMPO_TURNO - ms / 1000
    if restante < 0:
        return 0
    return restante


def turno_terminado(ms):
    if ms >= TIEMPO_TURNO * 1000:
        return True
    return False


# ---------------- Ayudas para la interfaz y el CPU ----------------

def columnas_disponibles(estado, jugador):
    disponibles = []
    for columna in range(1, NUM_POSICIONES + 1):
        if columna not in estado["disparos"][jugador - 1]:
            disponibles.append(columna)
    return disponibles


def elegir_posicion_cpu():
    return random.randint(1, NUM_POSICIONES)


def elegir_disparo_cpu(estado, jugador):
    disponibles = columnas_disponibles(estado, jugador)
    if len(disponibles) == 0:
        return 0
    return random.choice(disponibles)


def vista_para(estado, jugador):
    # Lo que 'jugador' puede ver. La nave rival vale 0 hasta que la
    # partida termina, así nadie puede espiar su posición.
    nave_rival = 0
    if estado["fase"] == FASE_FIN:
        nave_rival = estado["naves"][rival(jugador) - 1]

    mi_turno = False
    if estado["fase"] == FASE_DISPARO and estado["turno"] == jugador:
        mi_turno = True

    return {
        "jugador": jugador,
        "fase": estado["fase"],
        "mi_turno": mi_turno,
        "ronda": estado["ronda"],
        "ganador": estado["ganador"],
        "mi_nave": estado["naves"][jugador - 1],
        "nave_rival": nave_rival,
        "mis_disparos": estado["disparos"][jugador - 1],
        "disparos_rival": estado["disparos"][rival(jugador) - 1],
        "ultimo": estado["ultimo"],
        "total_disparos": estado["total_disparos"],
    }


def tablero_rival(estado, jugador):
    # Tablero rival como lista de 5 valores V_... (lo usa la demo de consola).
    tablero = []
    nave = estado["naves"][rival(jugador) - 1]
    for columna in range(1, NUM_POSICIONES + 1):
        if columna in estado["disparos"][jugador - 1]:
            if columna == nave:
                tablero.append(V_IMPACTO)
            else:
                tablero.append(V_FALLO)
        else:
            if estado["fase"] == FASE_FIN and columna == nave:
                tablero.append(V_NAVE)
            else:
                tablero.append(V_AGUA)
    return tablero