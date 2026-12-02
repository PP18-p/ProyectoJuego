# SPACE WAZE

Proyecto integrador de primer nivel · Lógica de Programación e Introducción a las Redes de Datos · UIDE · Paralelo C · **Equipo Nova**

Juego de naves por turnos para dos jugadores, hecho en Python con pygame. Cada
jugador esconde su nave en uno de 5 espacios y dispara por turnos a la zona del
rival. Gana el primero que acierta. Así ya no hace falta jugar con papel y lápiz,
nadie discute si un disparo acertó y nadie puede espiar la nave del otro.

## Integrantes

| Integrante | Parte |
|---|---|
| José Paredes | Interfaz con pygame y modo local (`ui.py`, `juego.py`) |
| Jhair Celi | Modo multijugador por sockets (`red.py`, `server.py`, `client.py`) |
| Dennis Toapanta | Lógica del juego, pruebas, sprites y README (`game_logic.py`, `tests/`, `assets/`) |

## Cómo ejecutarlo

Necesitas Python 3.10 o superior. Abre la carpeta del proyecto en la terminal.

```
py -m pip install -r requirements.txt   (instala pygame-ce)
py juego.py                             (juego con gráficos y menú)
py demo_consola.py                      (demo por consola contra la CPU)
py -m unittest -v                       (pruebas de game_logic.py)
```

Usamos **pygame-ce** porque el pygame original no se instala en Python 3.14.
En el código se importa igual: `import pygame`.

Si tu Windows reconoce el comando `python`, puedes usarlo en lugar de `py`.

### Modo multijugador (2 PC en la misma red LAN)

1. En la PC 1: `py juego.py` → **Crear partida en red**. La pantalla muestra la IP.
2. En la PC 2: `py juego.py` → **Unirse a partida** → escribir la IP de la PC 1.
3. Si Windows pregunta, permitir Python en el firewall (puerto **5555/TCP**).

## Controles

| Acción | Juego con gráficos (`juego.py`) | Demo de consola |
|---|---|---|
| Elegir espacio | Teclas `1`–`5`, flechas ← →, o clic en la columna | Escribir `1`–`5` + `Enter` |
| Confirmar (colocar nave o disparar ya) | `Enter` o `Espacio` | `Enter` |
| Perder el turno | Dejar pasar los 10 segundos | Escribir `0` + `Enter` |
| Jugar otra vez | `R` | — |
| Volver al menú / salir | `Esc` | `Ctrl + C` |

## Reglas

1. El tablero tiene **5 espacios** (`NUM_POSICIONES = 5`).
2. Cada jugador coloca **una nave** en un espacio secreto de **su propia zona**.
   Las dos naves pueden estar en el mismo número de columna, porque están en
   zonas distintas. Así el juego nunca revela dónde está la nave del rival.
3. Los jugadores disparan **por turnos** y empieza el Jugador 1.
4. Cada turno dura **10 segundos** (`TIEMPO_TURNO = 10`). Se dispara la última
   columna elegida. Si no se eligió ninguna, el jugador pierde el turno.
5. Si un jugador dispara a un espacio que ya usó, el disparo no vale y no gasta
   el turno. Lo mismo pasa con letras o números fuera de 1–5.
6. **Gana el primero que acierta** el espacio de la nave del otro. La partida
   termina en ese momento.
7. **No hay empate**: el que acierta primero gana y los espacios no se repiten,
   así que siempre gana el Jugador 1 o el Jugador 2.

## Estructura del estado

El estado de la partida es **un diccionario** que crea `crear_estado()`:

| Clave | Al inicio | Qué guarda |
|---|---|---|
| `"fase"` | `"colocar"` | `"colocar"`, `"disparo"` o `"fin"` |
| `"turno"` | `1` | Jugador al que le toca (1 o 2) |
| `"ronda"` | `1` | Número de ronda |
| `"ganador"` | `0` | 1, 2 o 0 si la partida sigue |
| `"naves"` | `[0, 0]` | Espacio de la nave de cada jugador (0 = sin colocar) |
| `"disparos"` | `[[], []]` | Espacios que ya disparó cada jugador |
| `"ultimo"` | `None` | `{"jugador", "columna", "acierto"}` del último disparo |
| `"total_disparos"` | `0` | Cuántos disparos hubo (sirve para animar cada uno) |

Ejemplo: el Jugador 1 disparó al 3 y falló, el Jugador 2 disparó al 1 y falló,
y vuelve a tirar el Jugador 1 en la ronda 2:

```python
{"fase": "disparo", "turno": 1, "ronda": 2, "ganador": 0,
 "naves": [3, 5], "disparos": [[3], [1]],
 "ultimo": {"jugador": 2, "columna": 1, "acierto": False}, "total_disparos": 2}
```

La interfaz y la red **no leen el estado completo**: usan `vista_para(estado, jugador)`,
que devuelve solo lo que ese jugador puede ver. La nave rival vale 0 hasta el final.

## Funciones

DF1 = partida, DF2 = validación de la jugada, DF3 = fin de la partida (diagramas RAPTOR de la Fase 2).

### Lógica: `game_logic.py` (sin `input` ni `print`)

| Función | Recibe | Devuelve | Diagrama |
|---|---|---|---|
| `crear_estado` | — | diccionario de estado | DF1 |
| `rival` | jugador (1 o 2) | 2 o 1 | DF3 |
| `convertir_jugada` | valor | entero (0 si no sirve) | DF2 |
| `es_turno_perdido` | valor | `True` si es 0 o `None` | DF2 |
| `validar_posicion` | valor | `[True/False, mensaje]` | DF2 |
| `validar_seleccion` | valor, usadas | `[True/False, mensaje]` | DF2 |
| `validar_disparo` | estado, jugador, valor | `[True/False, mensaje]` | DF2 |
| `colocar_nave` | estado, jugador, valor | `[True/False, mensaje]` | DF1 |
| `procesar_disparo` | estado, jugador, valor | `{"valido", "columna", "acierto", "mensaje"}` | DF2 y DF3 |
| `avanzar_turno` | estado | nada (cambia el estado) | DF1 |
| `determinar_ganador` | estado | 1, 2 o 0 | DF3 |
| `describir_disparo` | acierto, columna | texto | DF3 |
| `mensaje_final` | ganador, jugador | `"¡GANASTE!"` o `"PERDISTE"` | DF3 |
| `tiempo_restante` | milisegundos del turno | segundos que quedan | DF1 |
| `turno_terminado` | milisegundos del turno | `True` o `False` | DF1 |
| `columnas_disponibles` | estado, jugador | lista de espacios | DF2 |
| `elegir_posicion_cpu` | — | espacio al azar | DF1 |
| `elegir_disparo_cpu` | estado, jugador | espacio libre al azar | DF1 |
| `vista_para` | estado, jugador | diccionario con lo que ve el jugador | DF1 y DF3 |
| `tablero_rival` | estado, jugador | lista de valores `V_...` | DF3 |

### Interfaz: `ui.py` y `juego.py`

| Función | Archivo | Recibe | Devuelve |
|---|---|---|---|
| `iniciar_ventana` | `ui.py` | — | pantalla de pygame |
| `cargar_imagen` / `cargar_recursos` | `ui.py` | nombre del archivo / — | imagen / llena `IMAGENES` y `FUENTES` |
| `escribir` | `ui.py` | pantalla, texto, fuente, color, centro | — (dibuja) |
| `crear_estrellas` / `mover_estrellas` / `dibujar_estrellas` | `ui.py` | cantidad / estrellas, dt / pantalla, estrellas | lista de estrellas / — / — |
| `rect_columna` / `columna_en_punto` | `ui.py` | zona, columna / zona, punto | rectángulo / columna (0 si es fuera) |
| `dibujar_zona` | `ui.py` | pantalla, zona, título, color, activa | — (dibuja) |
| `crear_efecto` / `actualizar_efectos` / `dibujar_efectos` | `ui.py` | datos del efecto / efectos, dt / pantalla, efectos | efecto / lista nueva de efectos vivos / — |
| `lanzar_disparo` | `ui.py` | efectos, vista | — (agrega el láser) |
| `crear_boton` / `boton_presionado` | `ui.py` | texto, opción, x, y / evento, botón | botón / `True` o `False` |
| `leer_eleccion` / `es_confirmar` | `ui.py` | evento, zona, selección / evento | elección sin validar / `True` o `False` |
| `crear_turno` / `reiniciar_turno` / `turno_listo` | `ui.py` | — / turno, vista / turno, vista | diccionario del turno / — / `True` o `False` |
| `aplicar_validacion` / `avisar` | `ui.py` | turno, resultado, elección / turno, mensaje | — (cambia el turno) |
| `dibujar_partida` | `ui.py` | pantalla, vista, turno, segundos, efectos, ayuda, texto_fin | — (dibuja todo el tablero) |
| `menu_principal` | `juego.py` | pantalla, reloj, estrellas | opción elegida |
| `jugar_local` | `juego.py` | pantalla, reloj, estrellas | `"otra"` o `"menu"` |
| `main` | `juego.py` | — | — (arranca el juego) |

### Red: `red.py`, `server.py` y `client.py`

| Función | Archivo | Recibe | Devuelve |
|---|---|---|---|
| `enviar` / `recibir` | `red.py` | conexión, texto / conexión, pendiente | `True` o `False` / `[mensajes, pendiente, conectado]` |
| `vista_a_texto` / `texto_a_vista` | `red.py` | vista / texto | texto / vista |
| `obtener_ip_local` | `red.py` | — | IP de la PC |
| `crear_socket` / `esperar_conexion` | `server.py` | — / socket | socket servidor / conexión o `None` |
| `recibir_jugada` | `server.py` | conexión, pendiente | `[mensajes, pendiente, conectado]` |
| `procesar_resultado` | `server.py` | estado, mensaje | `""` o mensaje de error |
| `enviar_resultado` | `server.py` | conexión, estado, error | `True` o `False` |
| `pedir_ip` | `client.py` | pantalla, reloj, estrellas | IP escrita o `None` |
| `conectarse_al_servidor` | `client.py` | IP, pantalla, reloj, estrellas | conexión y detalle del error |
| `enviar_jugada` | `client.py` | conexión, tipo, valor | `True` o `False` |
| `recibir_resultado` | `client.py` | conexión, pendiente | resultados, pendiente, conectado |
| `mostrar_resultado` | `client.py` | pantalla, estrellas, vista, turno, efectos | — (dibuja) |
| `jugar` / `ejecutar` | `server.py` y `client.py` | conexión, pantalla, reloj, estrellas / pantalla, reloj, estrellas | detalle del fin / — |
| `actualizar_turno_red` / `leer_jugada_red` / `dibujar_partida_red` | `ui.py` | turno, vista, efectos, dt / evento, vista, turno / pantalla, estrellas, vista, turno, efectos | efectos y turno nuevo / jugada o `None` / — |
| `dibujar_aviso_red` / `mostrar_aviso_red` / `volver_al_menu` | `ui.py` | pantalla y textos / pantalla, reloj, estrellas y textos / evento | — / — / `True` si se presionó Esc |

Protocolo (texto, una línea por mensaje): el cliente envía `POS,3` o
`DISPARO,4` (`DISPARO,0` = se acabó el tiempo). El servidor responde
`ESTADO,...` con la vista del cliente o `ERROR,mensaje`. El servidor usa las
mismas funciones de `game_logic.py` que el modo local y es el único que decide
si un disparo acierta. Si el cliente no responde en 16 segundos, pierde el turno.

Prueba del protocolo en una sola PC, sin pygame:

```
py prueba_red.py vistas      (convierte la vista a texto y de vuelta)
py prueba_red.py servidor    (en una terminal)
py prueba_red.py cliente     (en otra terminal)
```

## Pruebas

Las pruebas están en `tests/test_game_logic.py` y se ejecutan con `py -m unittest -v`.

| Caso | Prueba |
|---|---|
| Valores inválidos `"a"`, `""`, `"2.5"`, `"-1"`, `0`, `6` | `TestValidacion` y `TestConversion` |
| Espacio repetido | `test_validar_seleccion_repetida` y `test_no_permite_repetir_disparo` |
| Texto inválido al disparar no gasta el turno | `test_disparo_con_texto_invalido_no_gasta_turno` |
| Disparar fuera de turno | `test_no_se_puede_disparar_fuera_de_turno` |
| Disparar antes de colocar las naves | `test_no_se_puede_disparar_antes_de_colocar` |
| Las naves pueden coincidir sin revelar nada | `test_naves_pueden_estar_en_la_misma_columna` |
| El Jugador 1 acierta en su primer disparo y gana | `test_jugador1_gana_en_el_primer_disparo` |
| El Jugador 2 gana después de que el 1 falla | `test_jugador2_gana_tras_fallo_del_1` |
| Turno perdido con 0 | `test_turno_perdido_con_cero` |
| 500 partidas CPU contra CPU, siempre con ganador | `test_500_partidas_cpu_siempre_terminan` |
| `vista_para` oculta la nave rival y trae todas las claves | `TestVista` |
| Tiempo del turno | `TestTiempo` |

Resultado esperado:

```
Ran 29 tests in 0.01s

OK
```

## Sprites

Están en `assets/sprites/`. Se dibujaron en 16×16 en Piskel y se exportaron
como PNG de 64×64. Los nombres no se cambian porque `ui.py` los carga por nombre.

| Archivo | Para qué sirve |
|---|---|
| `nave_jugador.png` | Nave azul, apuntando hacia arriba |
| `nave_rival.png` | Nave roja, apuntando hacia abajo |
| `laser.png` | El disparo |
| `mira.png` | Marca el espacio elegido |
| `fallo.png` | La X gris de un disparo fallido |
| `icono.png` | Ícono de la ventana |
| `explosion_0.png` … `explosion_5.png` | La explosión: el círculo crece y pasa de amarillo a gris |

## Cambios desde la Fase 3

- `game_logic.py` ya no tiene `input()` ni `print()`: son funciones que reciben
  datos y devuelven resultados, y `juego.py` las importa.
- El estado ya no son variables sueltas: es un solo diccionario.
- La validación revisa primero el formato y después el rango del 1 al 5.
- Se agregó el tiempo del turno (10 s) y la regla de perder el turno.
- Se agregó `vista_para`, que esconde la nave rival hasta el final.
- Las naves pueden estar en el mismo número de columna, para no revelar la del rival.
- Interfaz gráfica con pygame-ce: menú, sprites, láser, explosión animada y barra de tiempo.
- Modo multijugador cliente-servidor con sockets TCP.
- Se agregaron 29 pruebas automáticas y la demo de consola.

## Video de avance

[Ver el video en Google Drive](https://drive.google.com/file/d/1wq2PpJRVtc6BEGAtDl3wDdVhbjhv1FDw/view?usp=sharing)

## Licencia

Este proyecto se distribuye bajo la licencia MIT. El texto completo está en el
archivo `LICENSE`.

## Declaración de autoría

El diseño del juego, las reglas y los diagramas de la carpeta `diseno/` son del
Equipo Nova (Jhair Celi, José Paredes y Dennis Toapanta). Usamos herramientas de
IA como apoyo, como se explica en «Uso de IA». Revisamos todo lo que generaron,
lo ajustamos a nuestro diseño de la Fase 2 y ejecutamos el código para comprobar
que funciona. Cada integrante puede explicar su parte.

## Créditos

| Recurso | Autor o fuente | Dónde se usa | Licencia |
|---|---|---|---|
| Python 3 | Python Software Foundation | Todo el código | PSF License |
| pygame-ce | pygame community | Gráficos del juego | LGPL |
| RAPTOR | Martin C. Carlisle | Diagramas de `diseno/` | Uso libre |
| Piskel | Piskel | Edición de los sprites | Apache 2.0 |
| Sprites de `assets/sprites/` | Equipo Nova | Naves, láser, mira, fallo, ícono y explosión | Propios del proyecto |

### Uso de IA

| Herramienta | Para qué la usamos | Qué hicimos nosotros |
|---|---|---|
| Claude (Anthropic) | Propuso la división del trabajo y la estructura de archivos. Generó una primera versión del código de `ui.py` y `juego.py`, y adaptó `game_logic.py`, las pruebas y este README al estado con diccionarios. También ayudó a resolver la instalación de pygame-ce. | Revisamos y probamos todo el código, lo ajustamos a nuestros diagramas, jugamos partidas completas para comprobarlo y grabamos el video. |
| Asistente de IA (OpenCode) | Apoyo en la Fase 3 para pasar la lógica a funciones, escribir las pruebas y ordenar el README. | Comprobamos los nombres y mensajes con los diagramas `.rap` y ejecutamos las pruebas hasta verlas todas en `ok`. |