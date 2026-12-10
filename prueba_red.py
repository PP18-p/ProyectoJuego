# prueba_red.py: prueba los mensajes de red en una sola PC, sin pygame.

import argparse
import select
import socket
import time

import red

LOCAL = "127.0.0.1"
VISTA = {
    "jugador": 2, "fase": "colocar", "mi_turno": False,
    "mi_nave": 3, "nave_rival": 0, "ronda": 0,
    "total_disparos": 0, "ganador": 0,
    "mis_disparos": [], "disparos_rival": [], "ultimo": None,
}
JUGADAS = ["POS,3", "DISPARO,4", "DISPARO,0"] * 3 + ["DISPARO,5"]
RESPUESTAS = ["ESTADO," + red.vista_a_texto(VISTA)] * 9 + ["ERROR,Posición inválida"]


def probar_vistas():
    assert red.texto_a_vista(red.vista_a_texto(VISTA)) == VISTA
    vista = dict(VISTA, fase="fin", mis_disparos=[1, 3, 5], nave_rival=5,
                 ganador=2, ultimo={"jugador": 2, "columna": 5, "acierto": True})
    texto = red.vista_a_texto(vista)
    assert "1-3-5" in texto
    assert red.texto_a_vista(texto) == vista
    vista["fase"] = "disparar"
    assert red.texto_a_vista(red.vista_a_texto(vista))["nave_rival"] == 0
    print("Vistas: conversión correcta y nave rival oculta durante la partida.")


def esperar_datos(conexion, limite):
    tiempo = max(0, limite - time.monotonic())
    if not select.select([conexion], [], [], tiempo)[0]:
        raise TimeoutError("No llegaron datos a tiempo.")


def recibir_mensajes(conexion, cantidad):
    mensajes = []
    pendiente = b""
    limite = time.monotonic() + 5
    while len(mensajes) < cantidad:
        esperar_datos(conexion, limite)
        nuevos, pendiente, conectado = red.recibir(conexion, pendiente)
        assert conectado, "La conexión se cerró antes de completar la prueba."
        mensajes.extend(nuevos)
    assert pendiente == b""
    return mensajes


def enviar_mensajes(conexion, mensajes):
    for mensaje in mensajes:
        assert red.enviar(conexion, mensaje), "Falló el envío."


def servidor():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as escucha:
        escucha.bind((LOCAL, red.PUERTO))
        escucha.listen(1)
        escucha.settimeout(10)
        print("Servidor listo", flush=True)
        conexion, _ = escucha.accept()
        with conexion:
            conexion.setblocking(False)
            assert recibir_mensajes(conexion, 10) == JUGADAS
            enviar_mensajes(conexion, RESPUESTAS)
            print("Servidor: 10 mensajes recibidos y 10 enviados.", flush=True)

            # El cliente espera este acuse antes de mandar el resto de la línea.
            limite = time.monotonic() + 5
            parte = b"ERROR,Posici\xc3"
            pendiente = b""
            while len(pendiente) < len(parte):
                esperar_datos(conexion, limite)
                mensajes, pendiente, conectado = red.recibir(conexion, pendiente)
                assert mensajes == [] and conectado
            assert pendiente == parte
            assert red.recibir(conexion, pendiente) == [[], parte, True]
            enviar_mensajes(conexion, ["PARTE_RECIBIDA"])

            mensajes = []
            while len(mensajes) < 2:
                esperar_datos(conexion, limite)
                nuevos, pendiente, conectado = red.recibir(conexion, pendiente)
                assert conectado
                mensajes.extend(nuevos)
            assert mensajes == ["ERROR,Posición inválida", "DISPARO,0"]
            assert pendiente == b""
            esperar_datos(conexion, limite)
            assert red.recibir(conexion, b"") == [[], b"", False]
            print("Servidor: fragmentación UTF-8, dos líneas y cierre comprobados.")


def cliente():
    with socket.create_connection((LOCAL, red.PUERTO), timeout=5) as conexion:
        conexion.setblocking(False)
        enviar_mensajes(conexion, JUGADAS)
        assert recibir_mensajes(conexion, 10) == RESPUESTAS
        print("Cliente: 10 mensajes enviados y 10 recibidos.")
        conexion.sendall(b"ERROR,Posici\xc3")
        assert recibir_mensajes(conexion, 1) == ["PARTE_RECIBIDA"]
        conexion.sendall("\u00b3n inválida\nDISPARO,0\n".encode("utf-8")[1:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modo", choices=["vistas", "servidor", "cliente"])
    modo = parser.parse_args().modo
    {"vistas": probar_vistas, "servidor": servidor, "cliente": cliente}[modo]()