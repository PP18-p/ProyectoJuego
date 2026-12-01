"""Protocolo de texto de Space Waze. Usa solo la biblioteca estándar."""

import socket

PUERTO = 5555


def enviar(conexion, texto):
    try:
        conexion.sendall((texto + "\n").encode("utf-8"))
    except OSError:
        return False
    return True


def recibir(conexion, pendiente):
    """Devuelve las líneas completas, los bytes pendientes y la conexión activa."""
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


def vista_a_texto(vista):
    """Convierte la vista del destinatario al contenido de un mensaje ESTADO."""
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
