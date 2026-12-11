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

### Crear el .exe

```
py -m pip install pyinstaller
py -m PyInstaller SpaceWaze.spec --clean --noconfirm
```

El juego queda en `dist\SpaceWaze.exe` y no necesita Python para abrirse.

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
| Activar o quitar el sonido | `M` | — |
| Volver al menú / salir | `Esc` (o el botón «Salir» del menú) | `Ctrl + C` |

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

DF1 = partida, DF2 = validación de la jugada, DF3 = fin de la partida (diagramas RAPTOR de la carpeta `diseno/`). Las funciones marcadas con «— (Redes)» solo manejan la comunicación y no corresponden a un diagrama de Lógica.

### Lógica del juego

| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
|---|---|---|---|---|
| `crear_estado` | `game_logic.py` | — | diccionario de estado | DF1 |
| `rival` | `game_logic.py` | jugador (1 o 2) | 2 o 1 | DF3 |
| `convertir_jugada` | `game_logic.py` | valor | entero (0 si no sirve) | DF2 |
| `es_turno_perdido` | `game_logic.py` | valor | `True` si es 0 o `None` | DF2 |
| `validar_posicion` | `game_logic.py` | valor | `[True/False, mensaje]` | DF2 |
| `validar_seleccion` | `game_logic.py` | valor, usadas | `[True/False, mensaje]` | DF2 |
| `validar_disparo` | `game_logic.py` | estado, jugador, valor | `[True/False, mensaje]` | DF2 |
| `colocar_nave` | `game_logic.py` | estado, jugador, valor | `[True/False, mensaje]` | DF1 |
| `procesar_disparo` | `game_logic.py` | estado, jugador, valor | `{"valido", "columna", "acierto", "mensaje"}` | DF2 y DF3 |
| `avanzar_turno` | `game_logic.py` | estado | nada (cambia el estado) | DF1 |
| `determinar_ganador` | `game_logic.py` | estado | 1, 2 o 0 | DF3 |
| `describir_disparo` | `game_logic.py` | acierto, columna | texto | DF3 |
| `mensaje_final` | `game_logic.py` | ganador, jugador | `"¡GANASTE!"` o `"PERDISTE"` | DF3 |
| `tiempo_restante` | `game_logic.py` | milisegundos del turno | segundos que quedan | DF1 |
| `turno_terminado` | `game_logic.py` | milisegundos del turno | `True` o `False` | DF1 |
| `columnas_disponibles` | `game_logic.py` | estado, jugador | lista de espacios | DF2 |
| `elegir_posicion_cpu` | `game_logic.py` | — | espacio al azar | DF1 |
| `elegir_disparo_cpu` | `game_logic.py` | estado, jugador | espacio libre al azar | DF1 |
| `vista_para` | `game_logic.py` | estado, jugador | diccionario con lo que ve el jugador | DF1 y DF3 |
| `tablero_rival` | `game_logic.py` | estado, jugador | lista de valores `V_...` | DF3 |

### Interfaz y modo local

| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
|---|---|---|---|---|
| `menu_principal` | `juego.py` | pantalla, reloj, estrellas | opción elegida | DF1 |
| `jugar_local` | `juego.py` | pantalla, reloj, estrellas | `"otra"` o `"menu"` | DF1 |
| `main` | `juego.py` | — | — (arranca el juego) | DF1 |
| `iniciar_ventana` | `ui.py` | — | pantalla de pygame | DF1 |
| `cargar_imagen` / `cargar_recursos` | `ui.py` | nombre del archivo / — | imagen / llena `IMAGENES` y `FUENTES` | DF1 |
| `revisar_cierre` | `ui.py` | evento | — (cierra el juego con la X) | DF1 |
| `escribir` | `ui.py` | pantalla, texto, fuente, color, centro | — (dibuja) | DF1 |
| `crear_estrellas` / `mover_estrellas` / `dibujar_estrellas` | `ui.py` | cantidad / estrellas, dt / pantalla, estrellas | lista de estrellas / — / — | DF1 |
| `rect_columna` / `columna_en_punto` | `ui.py` | zona, columna / zona, punto | rectángulo / columna (0 si es fuera) | DF2 |
| `dibujar_zona` | `ui.py` | pantalla, zona, título, color, activa | — (dibuja) | DF1 |
| `crear_efecto` / `actualizar_efectos` / `dibujar_efectos` | `ui.py` | datos del efecto / efectos, dt / pantalla, efectos | efecto / lista nueva de efectos vivos / — | DF3 |
| `lanzar_disparo` | `ui.py` | efectos, vista | — (agrega el láser) | DF3 |
| `crear_boton` / `dibujar_boton` / `boton_presionado` | `ui.py` | texto, opción, x, y / pantalla, botón / evento, botón | botón / — / `True` o `False` | DF1 |
| `leer_eleccion` / `es_confirmar` | `ui.py` | evento, zona, selección, usadas / evento | elección sin validar / `True` o `False` | DF2 |
| `mover_seleccion` | `ui.py` | selección, paso, usadas | columna siguiente con las flechas, sin las usadas | DF2 |
| `crear_turno` / `clave_de` / `reiniciar_turno` | `ui.py` | — / vista / turno, vista | diccionario del turno / clave del turno / — | DF1 |
| `turno_listo` / `ms_transcurridos` | `ui.py` | turno, vista / turno | `True` o `False` / milisegundos | DF1 |
| `aplicar_validacion` / `avisar` | `ui.py` | turno, resultado, elección / turno, mensaje | — (cambia el turno) | DF2 |
| `texto_estado` / `texto_ultimo` | `ui.py` | vista | texto | DF1 y DF3 |
| `dibujar_centrado` | `ui.py` | pantalla, imagen, x, y | — (dibuja la imagen centrada) | DF1 |
| `dibujar_nave` / `dibujar_fallos` / `dibujar_barra_tiempo` | `ui.py` | pantalla y datos a dibujar | — (dibuja) | DF1 |
| `dibujar_final` | `ui.py` | pantalla, vista, texto_fin | — (dibuja GANASTE o PERDISTE) | DF3 |
| `dibujar_partida` | `ui.py` | pantalla, vista, turno, segundos, efectos, ayuda, texto_fin | — (dibuja todo el tablero) | DF1 y DF3 |

### Modo multijugador

| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
|---|---|---|---|---|
| `enviar` / `recibir` | `red.py` | conexión, texto / conexión, pendiente | `True` o `False` / `[mensajes, pendiente, conectado]` | — (Redes) |
| `vista_a_texto` / `texto_a_vista` | `red.py` | vista / texto | texto / vista | — (Redes) |
| `obtener_ip_local` | `red.py` | — | IP de la PC | — (Redes) |
| `vigilar_conexion` | `red.py` | conexión | `True` o `False` (detecta si se corta la red) | — (Redes) |
| `crear_socket` / `esperar_conexion` | `server.py` | — / socket | socket servidor / conexión o `None` | — (Redes) |
| `recibir_jugada` | `server.py` | conexión, pendiente | `[mensajes, pendiente, conectado]` | — (Redes) |
| `procesar_resultado` | `server.py` | estado, mensaje | `""` o mensaje de error | DF2 |
| `enviar_resultado` | `server.py` | conexión, estado, error | `True` o `False` | — (Redes) |
| `jugar` | `server.py` | conexión, pantalla, reloj, estrellas | detalle del fin | DF1 y DF3 |
| `pedir_ip` / `conectarse_al_servidor` | `client.py` | pantalla, reloj, estrellas / IP, pantalla, reloj, estrellas | IP o `None` / conexión y detalle del error | — (Redes) |
| `enviar_jugada` / `recibir_resultado` | `client.py` | conexión, tipo, valor / conexión, pendiente | `True` o `False` / resultados, pendiente, conectado | — (Redes) |
| `mostrar_resultado` | `client.py` | pantalla, estrellas, vista, turno, efectos | — (dibuja) | DF3 |
| `jugar` | `client.py` | conexión, pantalla, reloj, estrellas | detalle del fin | DF1 |
| `ejecutar` | `server.py` y `client.py` | pantalla, reloj, estrellas | — | DF1 |
| `actualizar_turno_red` | `ui.py` | turno, vista, efectos, dt | efectos y turno nuevo | DF1 |
| `leer_jugada_red` | `ui.py` | evento, vista, turno | jugada o `None` | DF2 |
| `dibujar_partida_red` | `ui.py` | pantalla, estrellas, vista, turno, efectos | — (dibuja) | DF1 y DF3 |
| `dibujar_aviso_red` / `mostrar_aviso_red` / `volver_al_menu` | `ui.py` | pantalla y textos / pantalla, reloj, estrellas y textos / evento | — / — / `True` si se presionó Esc | — (Redes) |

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
| Valores inválidos `"a"`, `""`, `"2.5"`, `"-1"`, `"²"`, `0`, `6` | `TestValidacion` y `TestConversion` |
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

## Cambios en la Fase 5

- Sonidos de 10 efectos, creados con `herramientas/generar_sonidos.py`. La tecla `M` los apaga.
- Frases graciosas al acertar, fallar, perder el turno, ganar y perder.
- Fuentes Orbitron y Exo 2, y botones del menú con efecto neón.
- El juego se puede crear como `.exe` con `SpaceWaze.spec`.
- `convertir_jugada` usa `try/except ValueError`, y `Ctrl + C` ya no termina con error.
- Los mensajes de error dicen qué estuvo mal y qué escribir, también en el menú y al escribir la IP.
- Las flechas saltan las columnas ya usadas.
- Los dos jugadores ven la pantalla final aunque el otro salga primero.
- El servidor rechaza a un tercer jugador y detecta si se corta la red.

## Video demostrativo

https://drive.google.com/file/d/1GHVOyJL-YWSD6b0WrfAPlX_Jcqv2pPEe/view?usp=sharing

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
| PyInstaller | PyInstaller Development Team | Crear el `.exe` | GPL con excepción para programas creados |
| Orbitron | The Orbitron Project Authors | Títulos y botones | SIL Open Font License 1.1 |
| Exo 2 | The Exo 2 Project Authors (Natanael Gama) | Textos del juego | SIL Open Font License 1.1 |
| Sprites de `assets/sprites/` | Equipo Nova | Naves, láser, mira, fallo, ícono y explosión | Propios del proyecto |
| Sonidos de `assets/sonidos/` | Equipo Nova | Efectos del juego, creados con `herramientas/generar_sonidos.py` | Propios del proyecto |

### Uso de IA

Cada integrante declara las herramientas de IA que usó en su parte. En todos
los casos revisamos el código, lo probamos y podemos explicarlo.

| Integrante y parte | Herramienta | Para qué la usamos | Qué hicimos nosotros |
|---|---|---|---|
| José Paredes · `ui.py`, `juego.py` | Claude (Anthropic) | Propuso la división del trabajo y la estructura de archivos. Generó una primera versión de `ui.py` y `juego.py`, explicada paso a paso. Ayudó a instalar pygame-ce, a unir las ramas en GitHub y a adaptar el `server.py` al estado con diccionarios. En la Fase 5 revisó todo el código, propuso las correcciones de manejo de errores y mensajes, y ayudó con el guion del video. | Escribí el código siguiendo los pasos, lo probé en cada etapa, jugué partidas completas y uní las partes del equipo en `main`. En la Fase 5 revisé las correcciones, las apliqué y las probé en Windows. |
| Dennis Toapanta · `game_logic.py`, `tests/`, `assets/`, README | Claude (Anthropic) | Apoyo para escribir `game_logic.py` y las pruebas. Claude adaptó `game_logic.py`, las pruebas y este README al estado con diccionarios y quitó la regla que revelaba la nave rival. | Revisé los cambios, ejecuté las pruebas hasta que pasaron todas y puedo explicar `game_logic.py` y las pruebas. |
| Jhair Celi · `red.py`, `server.py`, `client.py`, `prueba_red.py` | Claude (Anthropic) | Apoyo con los sockets: la conexión sin congelar la ventana, el envío de mensajes y la conversión de la vista a texto. | Probé la conexión entre dos PC y la desconexión, ejecuté `prueba_red.py` y puedo explicar `red.py`, `server.py` y `client.py`. |
| Equipo · Fase 3 | Asistente de IA (OpenCode) | Apoyo para pasar la lógica a funciones, escribir las pruebas y ordenar el README. | Comprobamos los nombres y mensajes con los diagramas `.rap` y ejecutamos las pruebas hasta verlas todas en `ok`. |