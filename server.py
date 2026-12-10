# server.py: jugador 1. Crea la partida en red y decide cada jugada.

import socket

import pygame

import game_logic as gl
import red
import ui

LIMITE_RIVAL_MS = 16000


def crear_socket():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind(("0.0.0.0", red.PUERTO))
        servidor.listen(1)
        servidor.setblocking(False)
    except OSError:
        servidor.close()
        raise
    return servidor


def esperar_conexion(servidor):
    try:
        conexion, _ = servidor.accept()
    except BlockingIOError:
        return None
    conexion.setblocking(False)
    return conexion


def recibir_jugada(conexion, pendiente):
    return red.recibir(conexion, pendiente)


def procesar_resultado(estado, mensaje):
    partes = mensaje.split(",")
    if len(partes) != 2:
        return "Formato de jugada inválido"

    tipo, valor = partes
    if tipo == "POS":
        resultado = gl.colocar_nave(estado, 2, valor)
        if not resultado[0]:
            return resultado[1]
    elif tipo == "DISPARO":
        resultado = gl.procesar_disparo(estado, 2, valor)
        if not resultado["valido"]:
            return resultado["mensaje"]
    else:
        return "Tipo de jugada desconocido"
    return ""

def enviar_resultado(conexion, estado, error=""):
    if error:
        return red.enviar(conexion, "ERROR," + error)
    vista = gl.vista_para(estado, 2)
    return red.enviar(conexion, "ESTADO," + red.vista_a_texto(vista))


def jugar(conexion, pantalla, reloj, estrellas):
    estado = gl.crear_estado()
    turno = ui.crear_turno()
    efectos = []
    pendiente = b""
    inicio_rival = None
    if not enviar_resultado(conexion, estado):
        return "El rival se desconectó"

    while True:
        dt = reloj.tick(ui.FPS) / 1000
        ahora = pygame.time.get_ticks()
        if inicio_rival is not None and ahora - inicio_rival >= LIMITE_RIVAL_MS:
            gl.procesar_disparo(estado, 2, 0)
            inicio_rival = None
            if not enviar_resultado(conexion, estado):
                return "El rival se desconectó"

        mensajes, pendiente, conectado = recibir_jugada(conexion, pendiente)
        if not conectado and estado["fase"] != "fin":
            return "El rival se desconectó"
        for mensaje in mensajes:
            error = procesar_resultado(estado, mensaje)
            if not error and estado["turno"] == 2 and estado["fase"] == "disparo":
                inicio_rival = ahora
            elif not error:
                inicio_rival = None
            if not enviar_resultado(conexion, estado, error):
                return "El rival se desconectó"

        vista = gl.vista_para(estado, 1)
        efectos, _ = ui.actualizar_turno_red(turno, vista, efectos, dt)
        jugada = None
        for evento in pygame.event.get():
            if ui.volver_al_menu(evento):
                return ""
            if jugada is None:
                jugada = ui.leer_jugada_red(evento, vista, turno)

        if (jugada is None and vista["mi_turno"] and ui.turno_listo(turno, vista)
                and gl.turno_terminado(ui.ms_transcurridos(turno))):
            jugada = ("DISPARO", turno["seleccion"])

        if jugada is not None:
            tipo, valor = jugada
            if tipo == "POS":
                resultado = gl.colocar_nave(estado, 1, valor)
                valido = resultado[0]
                error = resultado[1]
            else:
                resultado = gl.procesar_disparo(estado, 1, valor)
                valido = resultado["valido"]
                error = resultado["mensaje"]
            if valido:
                if estado["fase"] == "disparo" and estado["turno"] == 2:
                    inicio_rival = pygame.time.get_ticks()
                if not enviar_resultado(conexion, estado):
                    return "El rival se desconectó"
            else:
                ui.avisar(turno, error)

        ui.mover_estrellas(estrellas, dt)
        ui.dibujar_partida_red(pantalla, estrellas, gl.vista_para(estado, 1), turno, efectos)


def ejecutar(pantalla, reloj, estrellas):
    servidor = None
    conexion = None
    detalle = ""
    try:
        servidor = crear_socket()
        try:
            ip = red.obtener_ip_local()
        except OSError:
            ip = "IP no disponible"
        while conexion is None:
            dt = reloj.tick(ui.FPS) / 1000
            if any(ui.volver_al_menu(evento) for evento in pygame.event.get()):
                return
            ui.mover_estrellas(estrellas, dt)
            ui.dibujar_aviso_red(pantalla, estrellas, "Esperando conexión...", f"{ip}  |  Puerto {red.PUERTO}")
            conexion = esperar_conexion(servidor)
        servidor.close()  # ya hay dos jugadores: no se aceptan más
        red.vigilar_conexion(conexion)
        detalle = jugar(conexion, pantalla, reloj, estrellas)
    except OSError:
        detalle = "No se pudo crear la partida: cierra otro Space Waze abierto e intenta de nuevo"
    finally:
        if conexion is not None:
            conexion.close()
        if servidor is not None:
            servidor.close()

    if detalle:
        ui.mostrar_aviso_red(pantalla, reloj, estrellas, "Partida LAN", detalle)