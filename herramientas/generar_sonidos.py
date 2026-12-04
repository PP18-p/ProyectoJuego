"""
generar_sonidos.py - Crea los 10 efectos de sonido de Space Waze (Fase 5).
Solo usa la biblioteca estándar: wave, math, struct, random y os.
Se ejecuta UNA vez desde la carpeta del proyecto:  py herramientas/generar_sonidos.py
"""

import os
import math
import wave
import struct
import random

FRECUENCIA_MUESTREO = 22050  # muestras por segundo (calidad suficiente para efectos)
VOLUMEN_MAXIMO = 32767  # máximo de un número de 16 bits
CARPETA_HERRAMIENTAS = os.path.dirname(os.path.abspath(__file__))
CARPETA_SALIDA = os.path.normpath(
    os.path.join(CARPETA_HERRAMIENTAS, "..", "assets", "sonidos")
)


# ---------------- Piezas básicas ----------------
def tono(frecuencia_inicio, frecuencia_fin, duracion, volumen, forma):
    """Lista de muestras (-1 a 1). La frecuencia va de inicio a fin (sirve para 'barridos')."""
    muestras = []
    total = int(FRECUENCIA_MUESTREO * duracion)
    fase = 0.0
    for i in range(total):
        avance = i / total
        frecuencia = frecuencia_inicio + (frecuencia_fin - frecuencia_inicio) * avance
        fase += frecuencia / FRECUENCIA_MUESTREO
        posicion = fase % 1.0  # en qué parte de la onda vamos (0 a 1)
        if forma == "seno":
            valor = math.sin(2 * math.pi * posicion)
        elif forma == "cuadrada":
            valor = 1.0
            if posicion >= 0.5:
                valor = -1.0
        elif forma == "sierra":
            valor = 2 * posicion - 1
        else:  # "ruido"
            valor = random.uniform(-1, 1)
        muestras.append(valor * volumen)
    return muestras


def silencio(duracion):
    """Muestras en cero."""
    return [0.0] * int(FRECUENCIA_MUESTREO * duracion)


def envolvente(muestras, ataque, caida):
    """Sube el volumen al inicio (ataque) y lo baja al final (caida), en segundos. Evita 'clics'."""
    total = len(muestras)
    n_ataque = int(FRECUENCIA_MUESTREO * ataque)
    n_caida = int(FRECUENCIA_MUESTREO * caida)
    resultado = []
    for i in range(total):
        factor = 1.0
        if n_ataque > 0 and i < n_ataque:
            factor = i / n_ataque
        if n_caida > 0 and i > total - n_caida:
            factor = factor * (total - i) / n_caida
        resultado.append(muestras[i] * factor)
    return resultado


def apagar(muestras, rapidez):
    """Caída exponencial: el sonido se apaga poco a poco (explosiones, golpes)."""
    resultado = []
    for i in range(len(muestras)):
        resultado.append(muestras[i] * math.exp(-rapidez * i / FRECUENCIA_MUESTREO))
    return resultado


def suavizar(muestras, cantidad):
    """Filtro pasa-bajos simple: quita lo agudo. cantidad cerca de 0 = más grave."""
    resultado = []
    anterior = 0.0
    for valor in muestras:
        anterior = anterior + cantidad * (valor - anterior)
        resultado.append(anterior)
    return resultado


def mezclar(a, b):
    """Suma dos sonidos muestra por muestra (el más corto se rellena con silencio)."""
    largo = max(len(a), len(b))
    resultado = []
    for i in range(largo):
        valor = 0.0
        if i < len(a):
            valor += a[i]
        if i < len(b):
            valor += b[i]
        resultado.append(valor)
    return resultado


def nota(frecuencia, duracion, volumen, forma):
    """Una nota musical lista para usar (con envolvente para que no 'truene')."""
    return envolvente(
        tono(frecuencia, frecuencia, duracion, volumen, forma), 0.01, duracion * 0.4
    )


def guardar(nombre_archivo, muestras):
    """Escribe la lista de muestras como .wav mono de 16 bits."""
    ruta = os.path.join(CARPETA_SALIDA, nombre_archivo)
    datos = []
    for valor in muestras:
        if valor > 1:
            valor = 1
        if valor < -1:
            valor = -1
        datos.append(struct.pack("<h", int(valor * VOLUMEN_MAXIMO)))
    try:
        archivo = wave.open(ruta, "wb")
        archivo.setnchannels(1)
        archivo.setsampwidth(2)
        archivo.setframerate(FRECUENCIA_MUESTREO)
        archivo.writeframes(b"".join(datos))
        archivo.close()
    except OSError as error:
        print("No se pudo crear", nombre_archivo, "->", error)
        return False
    print("Creado:", ruta, "-", round(len(muestras) / FRECUENCIA_MUESTREO, 2), "s")
    return True


# ---------------- Los 10 sonidos ----------------
def sonido_laser():
    """Barrido de agudo a grave: 'piuuu'."""
    return envolvente(tono(1500, 220, 0.25, 0.35, "cuadrada"), 0.005, 0.12)


def sonido_explosion():
    """Ruido grave que se apaga + un retumbe."""
    ruido = suavizar(tono(0, 0, 0.9, 0.9, "ruido"), 0.08)
    retumbe = tono(70, 30, 0.9, 0.5, "seno")
    return apagar(mezclar(ruido, retumbe), 4.5)


def sonido_plop():
    """Gota que cae: seno que baja rápido."""
    return apagar(tono(650, 140, 0.16, 0.6, "seno"), 18)


def sonido_turno_perdido():
    """Dos notas tristes que bajan."""
    return nota(440, 0.22, 0.4, "seno") + silencio(0.05) + nota(330, 0.4, 0.4, "seno")


def sonido_victoria():
    """Arpegio Do-Mi-Sol-Do que sube, la última nota más larga."""
    sonido = []
    for frecuencia in [523, 659, 784]:
        sonido = sonido + nota(frecuencia, 0.12, 0.3, "cuadrada")
    sonido = sonido + nota(1047, 0.45, 0.3, "cuadrada")
    return suavizar(sonido, 0.35)


def sonido_derrota():
    """'Trombón triste': wah, wah, wah, waaah (la última con vibrato)."""
    sonido = []
    for frecuencia in [622, 587, 554]:
        sonido = sonido + nota(frecuencia, 0.32, 0.6, "sierra") + silencio(0.04)
    largo = int(FRECUENCIA_MUESTREO * 0.9)
    ultima = []
    fase = 0.0
    for i in range(largo):
        frecuencia = 523 + 10 * math.sin(
            2 * math.pi * 6 * i / FRECUENCIA_MUESTREO
        )  # vibrato
        fase += frecuencia / FRECUENCIA_MUESTREO
        ultima.append((2 * (fase % 1.0) - 1) * 0.6)
    sonido = sonido + envolvente(ultima, 0.01, 0.5)
    return suavizar(sonido, 0.3)  # quita lo áspero de la onda sierra


def sonido_blip():
    """Pitido corto y alegre."""
    return envolvente(tono(880, 1320, 0.07, 0.25, "cuadrada"), 0.003, 0.03)


def sonido_zumbido():
    """Bzzz grave de error."""
    return envolvente(tono(110, 100, 0.3, 0.35, "sierra"), 0.005, 0.08)


def sonido_clic():
    """Clic muy corto de botón."""
    return apagar(
        mezclar(tono(2000, 1800, 0.04, 0.4, "seno"), tono(0, 0, 0.04, 0.2, "ruido")),
        120,
    )


def sonido_tic():
    """Tic de reloj para los últimos 3 segundos."""
    return apagar(tono(1500, 1500, 0.06, 0.5, "seno"), 70)


def main():
    random.seed(7)  # mismo resultado cada vez que se ejecuta
    try:
        os.makedirs(CARPETA_SALIDA, exist_ok=True)
    except OSError as error:
        print("No se pudo crear la carpeta", CARPETA_SALIDA, "->", error)
        return
    guardar("laser.wav", sonido_laser())
    guardar("explosion.wav", sonido_explosion())
    guardar("plop.wav", sonido_plop())
    guardar("turno_perdido.wav", sonido_turno_perdido())
    guardar("victoria.wav", sonido_victoria())
    guardar("derrota.wav", sonido_derrota())
    guardar("blip.wav", sonido_blip())
    guardar("zumbido.wav", sonido_zumbido())
    guardar("clic.wav", sonido_clic())
    guardar("tic.wav", sonido_tic())
    print("Listo: 10 sonidos en assets/sonidos/")


if __name__ == "__main__":
    main()
