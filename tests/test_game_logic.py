"""Pruebas de game_logic.py (Fase 4).

Se ejecutan desde la carpeta del repositorio con:

    py -m unittest -v
"""

import unittest

import game_logic as g


def partida_lista(nave1=1, nave2=5):
    # Deja las dos naves colocadas y la partida en fase de disparo.
    estado = g.crear_estado()
    g.colocar_nave(estado, 1, nave1)
    g.colocar_nave(estado, 2, nave2)
    return estado


class TestEstado(unittest.TestCase):

    def test_estado_inicial(self):
        estado = g.crear_estado()
        self.assertEqual(estado["fase"], g.FASE_COLOCAR)
        self.assertEqual(estado["turno"], 1)
        self.assertEqual(estado["ronda"], 1)
        self.assertEqual(estado["naves"], [0, 0])
        self.assertEqual(estado["disparos"], [[], []])
        self.assertEqual(estado["ultimo"], None)
        self.assertEqual(estado["ganador"], 0)
        self.assertEqual(estado["total_disparos"], 0)
        self.assertEqual(g.determinar_ganador(estado), 0)

    def test_rival(self):
        self.assertEqual(g.rival(1), 2)
        self.assertEqual(g.rival(2), 1)

    def test_colocar_naves_cambia_fase(self):
        estado = g.crear_estado()
        self.assertTrue(g.colocar_nave(estado, 1, 3)[0])
        self.assertEqual(estado["fase"], g.FASE_COLOCAR)
        self.assertTrue(g.colocar_nave(estado, 2, 4)[0])
        self.assertEqual(estado["fase"], g.FASE_DISPARO)
        self.assertEqual(estado["naves"], [3, 4])
        self.assertEqual(estado["turno"], 1)

    def test_naves_pueden_estar_en_la_misma_columna(self):
        # Cada jugador tiene su zona: coincidir no debe dar error
        # (un error revelaría dónde está la nave del rival).
        estado = g.crear_estado()
        g.colocar_nave(estado, 1, 3)
        resultado = g.colocar_nave(estado, 2, 3)
        self.assertTrue(resultado[0])
        self.assertEqual(estado["naves"], [3, 3])

    def test_colocar_nave_invalida(self):
        estado = g.crear_estado()
        resultado = g.colocar_nave(estado, 1, "a")
        self.assertFalse(resultado[0])
        self.assertEqual(estado["naves"], [0, 0])


class TestConversion(unittest.TestCase):

    def test_numeros_y_textos_validos(self):
        self.assertEqual(g.convertir_jugada(3), 3)
        self.assertEqual(g.convertir_jugada("3"), 3)
        self.assertEqual(g.convertir_jugada(" 3 "), 3)
        self.assertEqual(g.convertir_jugada("5"), 5)

    def test_invalidos_devuelven_cero(self):
        valores = ["a", "", "   ", "2.5", "-1", 2.5, None]
        for valor in valores:
            self.assertEqual(g.convertir_jugada(valor), 0)

    def test_booleanos_no_son_numeros(self):
        self.assertEqual(g.convertir_jugada(True), 0)
        self.assertEqual(g.convertir_jugada(False), 0)


class TestValidacion(unittest.TestCase):

    def test_validar_posicion_correcta(self):
        for numero in range(1, g.NUM_POSICIONES + 1):
            resultado = g.validar_posicion(numero)
            self.assertTrue(resultado[0])
            self.assertIn(str(numero), resultado[1])

    def test_validar_posicion_invalidos(self):
        valores = ["a", "", "2.5", "-1", 0, 6]
        for valor in valores:
            resultado = g.validar_posicion(valor)
            self.assertFalse(resultado[0])
            self.assertIn("1 al 5", resultado[1])

    def test_mensaje_exacto_para_letra(self):
        self.assertEqual(
            g.validar_posicion("a"),
            [False, "'a' no es válido: escribe un número del 1 al 5"]
        )

    def test_validar_seleccion_repetida(self):
        resultado = g.validar_seleccion(2, [2, 4])
        self.assertFalse(resultado[0])
        self.assertIn("usada", resultado[1])

    def test_validar_seleccion_disponible(self):
        self.assertTrue(g.validar_seleccion(3, [2, 4])[0])


class TestDisparos(unittest.TestCase):

    def test_no_se_puede_disparar_antes_de_colocar(self):
        estado = g.crear_estado()
        resultado = g.procesar_disparo(estado, 1, 1)
        self.assertFalse(resultado["valido"])
        self.assertEqual(estado["fase"], g.FASE_COLOCAR)
        self.assertEqual(estado["disparos"], [[], []])

    def test_no_se_puede_disparar_fuera_de_turno(self):
        estado = partida_lista()
        resultado = g.procesar_disparo(estado, 2, 1)
        self.assertFalse(resultado["valido"])
        self.assertIn("turno", resultado["mensaje"].lower())
        self.assertEqual(estado["disparos"], [[], []])
        self.assertEqual(estado["turno"], 1)

    def test_disparo_con_texto_invalido_no_gasta_turno(self):
        estado = partida_lista()
        resultado = g.procesar_disparo(estado, 1, "a")
        self.assertFalse(resultado["valido"])
        self.assertEqual(estado["turno"], 1)
        self.assertEqual(estado["total_disparos"], 0)

    def test_jugador1_gana_en_el_primer_disparo(self):
        estado = partida_lista(nave1=1, nave2=3)
        resultado = g.procesar_disparo(estado, 1, 3)
        self.assertTrue(resultado["valido"])
        self.assertEqual(resultado["columna"], 3)
        self.assertTrue(resultado["acierto"])
        self.assertIn("Impacto", resultado["mensaje"])
        self.assertEqual(estado["fase"], g.FASE_FIN)
        self.assertEqual(estado["ganador"], 1)
        self.assertEqual(g.determinar_ganador(estado), 1)
        self.assertEqual(estado["ultimo"], {"jugador": 1, "columna": 3, "acierto": True})
        self.assertEqual(g.mensaje_final(1, 1), "¡GANASTE!")
        self.assertEqual(g.mensaje_final(1, 2), "PERDISTE")

    def test_jugador2_gana_tras_fallo_del_1(self):
        estado = partida_lista(nave1=1, nave2=5)
        g.procesar_disparo(estado, 1, 2)
        self.assertEqual(estado["turno"], 2)
        # El jugador 2 gana si acierta la nave del jugador 1 (columna 1).
        resultado = g.procesar_disparo(estado, 2, 1)
        self.assertTrue(resultado["valido"])
        self.assertEqual(resultado["columna"], 1)
        self.assertTrue(resultado["acierto"])
        self.assertEqual(estado["ganador"], 2)
        self.assertEqual(estado["fase"], g.FASE_FIN)

    def test_turno_perdido_con_cero(self):
        estado = partida_lista()
        resultado = g.procesar_disparo(estado, 1, 0)
        self.assertTrue(resultado["valido"])
        self.assertEqual(resultado["columna"], 0)
        self.assertFalse(resultado["acierto"])
        self.assertEqual(estado["turno"], 2)
        self.assertEqual(estado["disparos"], [[], []])
        self.assertEqual(estado["ultimo"], {"jugador": 1, "columna": 0, "acierto": False})
        self.assertEqual(estado["total_disparos"], 1)

    def test_no_permite_repetir_disparo(self):
        estado = partida_lista()
        g.procesar_disparo(estado, 1, 2)
        g.procesar_disparo(estado, 2, 3)
        resultado = g.procesar_disparo(estado, 1, 2)
        self.assertFalse(resultado["valido"])
        self.assertIn("usada", resultado["mensaje"])
        self.assertEqual(estado["disparos"][0], [2])
        self.assertEqual(estado["turno"], 1)

    def test_ronda_sube_al_volver_al_jugador1(self):
        estado = partida_lista()
        g.procesar_disparo(estado, 1, 2)
        g.procesar_disparo(estado, 2, 3)
        self.assertEqual(estado["turno"], 1)
        self.assertEqual(estado["ronda"], 2)
        self.assertEqual(estado["total_disparos"], 2)

    def test_no_se_puede_disparar_despues_del_fin(self):
        estado = partida_lista(nave1=1, nave2=3)
        g.procesar_disparo(estado, 1, 3)
        resultado = g.procesar_disparo(estado, 2, 1)
        self.assertFalse(resultado["valido"])
        self.assertIn("terminó", resultado["mensaje"])


class TestVista(unittest.TestCase):

    def test_oculta_la_nave_rival_mientras_juega(self):
        estado = partida_lista(nave1=1, nave2=4)
        g.procesar_disparo(estado, 1, 2)
        vista = g.vista_para(estado, 1)
        self.assertEqual(vista["nave_rival"], 0)
        self.assertEqual(vista["mi_nave"], 1)
        self.assertEqual(vista["mis_disparos"], [2])
        self.assertFalse(vista["mi_turno"])
        self.assertNotIn(g.V_NAVE, g.tablero_rival(estado, 1))

    def test_muestra_la_nave_al_terminar(self):
        estado = partida_lista(nave1=1, nave2=4)
        g.procesar_disparo(estado, 1, 2)
        g.procesar_disparo(estado, 2, 1)
        self.assertEqual(estado["fase"], g.FASE_FIN)
        self.assertEqual(g.vista_para(estado, 1)["nave_rival"], 4)
        self.assertEqual(g.tablero_rival(estado, 1)[3], g.V_NAVE)

    def test_vista_tiene_todas_las_claves(self):
        vista = g.vista_para(partida_lista(), 2)
        claves = ["jugador", "fase", "mi_turno", "ronda", "ganador", "mi_nave",
                  "nave_rival", "mis_disparos", "disparos_rival", "ultimo", "total_disparos"]
        for clave in claves:
            self.assertIn(clave, vista)


class TestTiempo(unittest.TestCase):

    def test_tiempo_restante(self):
        self.assertEqual(g.tiempo_restante(0), 10)
        self.assertEqual(g.tiempo_restante(3000), 7)
        self.assertEqual(g.tiempo_restante(20000), 0)

    def test_turno_terminado(self):
        self.assertFalse(g.turno_terminado(3000))
        self.assertTrue(g.turno_terminado(10000))
        self.assertTrue(g.turno_terminado(11000))


class TestColumnasYCPU(unittest.TestCase):

    def test_columnas_disponibles(self):
        estado = partida_lista()
        self.assertEqual(g.columnas_disponibles(estado, 1), [1, 2, 3, 4, 5])
        g.procesar_disparo(estado, 1, 3)
        self.assertEqual(g.columnas_disponibles(estado, 1), [1, 2, 4, 5])

    def test_500_partidas_cpu_siempre_terminan(self):
        for numero in range(500):
            estado = g.crear_estado()
            coloque1 = g.colocar_nave(estado, 1, g.elegir_posicion_cpu())
            coloque2 = g.colocar_nave(estado, 2, g.elegir_posicion_cpu())
            self.assertTrue(coloque1[0], f"partida {numero}")
            self.assertTrue(coloque2[0], f"partida {numero}")
            self.assertEqual(estado["fase"], g.FASE_DISPARO)

            seguridad = 0
            while g.determinar_ganador(estado) == 0 and seguridad < 20:
                jugador = estado["turno"]
                columna = g.elegir_disparo_cpu(estado, jugador)
                g.procesar_disparo(estado, jugador, columna)
                seguridad = seguridad + 1

            self.assertIn(g.determinar_ganador(estado), (1, 2), f"partida {numero}")
            self.assertEqual(estado["fase"], g.FASE_FIN, f"partida {numero}")
            self.assertLessEqual(seguridad, 10, f"partida {numero}")


if __name__ == "__main__":
    unittest.main()