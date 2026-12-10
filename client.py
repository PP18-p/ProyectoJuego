# client.py: jugador 2. Se conecta al servidor con su IP.

import errno
import ipaddress
import select
import socket

import pygame

import game_logic as gl
import red
import ui

CONECTANDO = (errno.EINPROGRESS, errno.EWOULDBLOCK, errno.EALREADY, 10035, 10036, 10037)


def pedir_ip(pantalla, reloj, estrellas):
    ip = ""
    error = ""
    while True:
        dt = reloj.tick(ui.FPS) / 1000
        for evento in pygame.event.get():
            if ui.volver_al_menu(evento):
                return None
            if evento.type != pygame.KEYDOWN:
                continue
            if evento.key == pygame.K_BACKSPACE:
                ip = ip[:-1]
                error = ""
            elif ui.es_confirmar(evento):
                try:
                    return str(ipaddress.IPv4Address(ip))
                except ValueError:
                    error = "IP no válida: escribe 4 números con puntos, por ejemplo 192.168.1.10"
            elif len(ip) < 15 and evento.unicode in "0123456789." and evento.unicode:
                ip += evento.unicode
                error = ""

        ui.mover_estrellas(estrellas, dt)
        ui.dibujar_aviso_red(pantalla, estrellas, "IP del servidor", ip or "Escribe la IP que muestra el servidor")
        if error:
            ui.escribir(pantalla, error, "chica", ui.COLORES["rojo"], [ui.ANCHO // 2, 345])
            pygame.display.flip()


# Espera hasta tres segundos mientras sigue atendiendo la ventana.
def conectarse_al_servidor(ip, pantalla, reloj, estrellas):
    conexion = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    conectada = False
    try:
        conexion.setblocking(False)
        ui.dibujar_aviso_red(pantalla, estrellas, "Conectando...", ip)
        resultado = conexion.connect_ex((ip, red.PUERTO))
        if resultado == 0:
            conectada = True
            return conexion, ""
        if resultado not in CONECTANDO:
            return None, f"No hay partida en {ip}: revisa la IP y que el rival haya creado la partida"

        limite = pygame.time.get_ticks() + 3000
        while pygame.time.get_ticks() < limite:
            dt = reloj.tick(ui.FPS) / 1000
            if any(ui.volver_al_menu(evento) for evento in pygame.event.get()):
                return None, ""
            _, escritura, errores = select.select([], [conexion], [conexion], 0)
            if escritura or errores:
                resultado = conexion.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR)
                if resultado:
                    return None, f"No hay partida en {ip}: revisa la IP y que el rival haya creado la partida"
                conectada = True
                return conexion, ""
            ui.mover_estrellas(estrellas, dt)
            ui.dibujar_aviso_red(pantalla, estrellas, "Conectando...", ip)
        return None, f"{ip} no respondió: revisa la IP, la red y el firewall (puerto 5555)"
    except OSError as error:
        return None, f"Error de conexión: {error}"
    finally:
        if not conectada:
            conexion.close()


def enviar_jugada(conexion, tipo, valor):
    return red.enviar(conexion, f"{tipo},{valor}")


def recibir_resultado(conexion, pendiente):
    mensajes, pendiente, conectado = red.recibir(conexion, pendiente)
    resultados = []
    for mensaje in mensajes:
        tipo, separador, contenido = mensaje.partition(",")
        if separador and tipo == "ESTADO":
            resultados.append((tipo, red.texto_a_vista(contenido)))
        elif separador and tipo == "ERROR":
            resultados.append((tipo, contenido))
    return resultados, pendiente, conectado


def mostrar_resultado(pantalla, estrellas, vista, turno, efectos):
    ui.dibujar_partida_red(pantalla, estrellas, vista, turno, efectos)


def jugar(conexion, pantalla, reloj, estrellas):
    vista = None
    turno = ui.crear_turno()
    efectos = []
    pendiente = b""
    enviado = False

    while True:
        dt = reloj.tick(ui.FPS) / 1000
        try:
            resultados, pendiente, conectado = recibir_resultado(conexion, pendiente)
        except ValueError:
            return "El servidor envió un estado inválido"

        error = ""
        for tipo, resultado in resultados:
            if tipo == "ESTADO":
                if vista is None or ui.clave_de(vista) != ui.clave_de(resultado):
                    enviado = False
                vista = resultado
            else:
                enviado = False
                error = resultado

        if not conectado and (vista is None or vista["fase"] != "fin"):
            return "El rival se desconectó"
        if vista is not None:
            efectos, _ = ui.actualizar_turno_red(turno, vista, efectos, dt)
        if error:
            ui.avisar(turno, error)

        for evento in pygame.event.get():
            if ui.volver_al_menu(evento):
                return ""
            if vista is not None and not enviado:
                jugada = ui.leer_jugada_red(evento, vista, turno)
                if jugada is not None:
                    if not enviar_jugada(conexion, *jugada):
                        return "El rival se desconectó"
                    enviado = True

        if (vista is not None and vista["mi_turno"] and not enviado
                and ui.turno_listo(turno, vista)
                and gl.turno_terminado(ui.ms_transcurridos(turno))):
            if not enviar_jugada(conexion, "DISPARO", turno["seleccion"]):
                return "El rival se desconectó"
            enviado = True

        ui.mover_estrellas(estrellas, dt)
        if vista is None:
            ui.dibujar_aviso_red(pantalla, estrellas, "Conectado", "Esperando el estado de la partida...")
        else:
            mostrar_resultado(pantalla, estrellas, vista, turno, efectos)


def ejecutar(pantalla, reloj, estrellas):
    ip = pedir_ip(pantalla, reloj, estrellas)
    if ip is None:
        return
    conexion, detalle = conectarse_al_servidor(ip, pantalla, reloj, estrellas)
    if conexion is not None:
        with conexion:
            red.vigilar_conexion(conexion)
            detalle = jugar(conexion, pantalla, reloj, estrellas)
    if detalle:
        ui.mostrar_aviso_red(pantalla, reloj, estrellas, "Partida LAN", detalle)