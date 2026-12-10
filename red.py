# red.py: envía y recibe los mensajes por la red.

import socket

PUERTO = 5555


# Pide al sistema que detecte si el otro equipo perdió la red (unos 15 s).
def vigilar_conexion(conexion):
    try:
        conexion.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
        conexion.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPIDLE, 5)
        conexion.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPINTVL, 2)
        conexion.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPCNT, 5)
    except OSError:
        return False
    return True


def enviar(conexion, texto):
    try:
        conexion.sendall((texto + "\n").encode("utf-8"))
    except OSError:
        return False
    return True


# Devuelve las líneas completas, los bytes pendientes y la conexión activa.
def recibir(conexion, pendiente):
    try:
        datos = conexion.recv(1024)
    except BlockingIOError:
        return [[], pendiente, True]
    except OSError:
        return [[], pendiente, False]

    if datos == b"":
        return [[], pendiente, False]

    partes = (pendiente + datos).split(b"\n")
    mensajes = [linea.decode("utf-8", errors="replace") for linea in partes[:-1]]
    return [mensajes, partes[-1], True]


# Convierte la vista del destinatario al contenido de un mensaje ESTADO.
def vista_a_texto(vista):
    ultimo = vista["ultimo"]
    campos_ultimo = ["", "", ""]
    if ultimo is not None:
        campos_ultimo = [ultimo["jugador"], ultimo["columna"], int(ultimo["acierto"])]

    nave_rival = vista["nave_rival"] if vista["fase"] == "fin" else 0
    campos = [
        vista["jugador"], vista["fase"], int(vista["mi_turno"]),
        vista["mi_nave"], nave_rival, vista["ronda"],
        vista["total_disparos"], vista["ganador"],
        "-".join(str(columna) for columna in vista["mis_disparos"]),
        "-".join(str(columna) for columna in vista["disparos_rival"]),
        *campos_ultimo,
    ]
    return ",".join(str(campo) for campo in campos)


def texto_a_vista(texto):
    jugador, fase, mi_turno, mi_nave, nave_rival, ronda, total, ganador, mis_disparos, disparos_rival, autor, columna, acierto = texto.split(",")
    ultimo = None
    if autor != "":
        ultimo = {
            "jugador": int(autor),
            "columna": int(columna),
            "acierto": bool(int(acierto)),
        }

    return {
        "jugador": int(jugador),
        "fase": fase,
        "mi_turno": bool(int(mi_turno)),
        "mi_nave": int(mi_nave),
        "nave_rival": int(nave_rival),
        "ronda": int(ronda),
        "total_disparos": int(total),
        "ganador": int(ganador),
        "mis_disparos": [int(valor) for valor in mis_disparos.split("-") if valor],
        "disparos_rival": [int(valor) for valor in disparos_rival.split("-") if valor],
        "ultimo": ultimo,
    }


def obtener_ip_local():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as conexion:
        conexion.connect(("10.255.255.255", 1))
        return conexion.getsockname()[0]