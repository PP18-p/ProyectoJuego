# SPACEWAZE

Proyecto integrador de primer nivel · Lógica de Programación · UIDE · Paralelo C

Juego por turnos para dos jugadores con modo local y modo multijugador cliente-servidor en red LAN.

## Integrantes

- Jhair Celi
- José Paredes
- Dennis Toapanta

## Cómo ejecutarlo

En Windows, con Python 3.14, ejecuta estos comandos desde la carpeta del proyecto:

```powershell
py -3.14 -m pip install pygame-ce
py -3.14 juego.py
```

### Partida LAN

1. Conecta los dos equipos al mismo router. En el primer equipo, elige **Crear partida en red**.
2. En el segundo, elige **Unirse a partida** y escribe la IPv4 que muestra el servidor.
3. Cada jugador elige una columna para su nave y confirma con Enter. Luego se alternan los disparos.
4. Para comprobar la desconexión, cierra la ventana del cliente durante una partida. El servidor debe mostrar «El rival se desconectó».

El servidor escucha en el puerto TCP 5555. Si Windows solicita permiso para Python en el equipo servidor, permite el acceso en redes privadas.

### Prueba del protocolo en una sola PC

Primero ejecuta `py -3.14 prueba_red.py vistas`. Después ejecuta `py -3.14 prueba_red.py servidor` en una terminal y `py -3.14 prueba_red.py cliente` en otra. La prueba comprueba diez mensajes en cada sentido, fragmentación de líneas y cierre de la conexión.

## Estructura del repositorio

| Archivo | Función |
|---|---|
| `juego.py` | Menú y partida local contra el CPU |
| `game_logic.py` | Validación de jugadas, turnos y fin de partida |
| `ui.py` | Dibujo y controles con Pygame |
| `server.py` | Partida LAN y validación de las jugadas del cliente |
| `client.py` | Conexión, envío de jugadas y dibujo del estado recibido |
| `red.py` y `prueba_red.py` | Protocolo TCP y prueba de consola |
| `diseno/` | Diagramas de RAPTOR |

## Del diseño al código de la Fase 3

Las referencias de esta tabla corresponden a la versión de consola de esa fase.

| Diagrama de la Fase 2 | Archivo y líneas | Qué cambió al traducirlo |
|---|---|---|
| DF1 Partida completa (solo el menú) | `juego.py`, líneas 1-40 | El Loop de RAPTOR (sale cuando `opcion = 3`) pasó a ser un `while opcion != 3`. La validación de la opción revisa el texto con `not in ("1", "2", "3")` antes de convertirlo con `int()`, para que una letra no haga caer el programa. El texto del menú se guardó en una variable para no repetirlo. Las opciones 1 y 2 por ahora solo muestran un mensaje; la partida completa y la conexión se programan en la Fase 4. |
| DF2 Validación de la jugada | `game_logic.py`, líneas 1-42 | El Loop de RAPTOR (sale cuando `entrada = 0`) pasó a ser un `while entrada != 0`. Se agregó `isdigit()` para que letras o decimales no hagan caer el programa (validación por formato), porque `input` devuelve texto. El lado «No» del rombo pasó a `elif entrada != 0` para que el 0 termine el bucle sin mostrar error. La concatenación con `+` pasó a f-strings. |
| DF3 Fin de la partida | `game_logic.py`, líneas 44-69 | Ya no usa su propio estado de ejemplo: toma `turno`, las naves y `eleccion` de DF2. El rombo `turno = 1` pasó a `if/else` para identificar al rival y su nave. La condición de acierto se tradujo a `eleccion != 0 and eleccion == nave_rival`. Los dos rombos finales pasaron a un solo `if/elif/else`: gana el Jugador 1, gana el Jugador 2 o la partida continúa. Según el RF-11 no existe empate, así que ese caso queda en el `else`. |

## Video explicativo

(https://drive.google.com/file/d/1wq2PpJRVtc6BEGAtDl3wDdVhbjhv1FDw/view?usp=sharing)

## Licencia

Este proyecto se distribuye bajo la licencia MIT. El texto completo está en el archivo `LICENSE`.

## Declaración de autoría

## Declaración de autoría

Declaramos que el código de este repositorio (`juego.py`, `game_logic.py`, `server.py` y `client.py`) y los diagramas de la carpeta `diseno/` fueron hechos por los integrantes del Equipo Nova: Jhair Celi, José Paredes y Dennis Toapanta. Usamos una herramienta de IA como apoyo, como se detalla en la sección «Uso de IA»: revisamos todo lo que nos sugirió, lo ajustamos a nuestro diseño de la Fase 2 y ejecutamos el código para comprobar que funciona. Los recursos de terceros que usamos están citados en la sección «Créditos».

## Créditos

| Recurso (código, librería, imagen…) | Autor o fuente | Dónde se usa | Licencia |
|---|---|---|---|
| Python 3 (sin librerías externas) | Python Software Foundation | Todo el código | PSF License |
| RAPTOR | Martin C. Carlisle | Diagramas de la carpeta `diseno/` | Uso libre |

No se usó código, imágenes ni librerías de terceros.

### Uso de IA

| Herramienta | Para qué la usamos | Qué revisamos o cambiamos nosotros |
|---|---|---|
| Claude (Anthropic) | Como tutor para guiar la traducción de DF2 a Python, revisar el código, armar los comentarios de RF de `juego.py` y `game_logic.py` y los comentarios de `server.py` y `client.py`, revisar este README y editar el video (unir las partes, intro, cierre, transiciones y nivel de audio). | Escribimos el código de `juego.py` y `game_logic.py`, elegimos los nombres de variables siguiendo los diagramas, hicimos las pruebas de escritorio y ejecutamos el código. Grabamos las explicaciones del video. Ajustamos los comentarios y el README a nuestra versión final. |
