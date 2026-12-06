import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import inventario


class InventarioTests(unittest.TestCase):
    def setUp(self):
        self.inventario_original = inventario.inventario

    def tearDown(self):
        inventario.inventario = self.inventario_original

    def test_json_danado_se_respalda_sin_sobrescribirlo(self):
        contenido_original = "[contenido incompleto"

        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "inventario.json"
            ruta.write_text(contenido_original, encoding="utf-8")

            with patch.object(inventario, "ARCHIVO", ruta):
                with self.assertRaisesRegex(ValueError, "archivo JSON esta dañado"):
                    inventario.cargar_inventario()

            self.assertEqual(ruta.read_text(encoding="utf-8"), contenido_original)
            respaldo = Path(str(ruta) + ".corrupto")
            self.assertEqual(respaldo.read_text(encoding="utf-8"), contenido_original)

    def test_estructura_json_invalida_no_se_sobrescribe(self):
        contenido_original = '{"articulos": []}'

        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "inventario.json"
            ruta.write_text(contenido_original, encoding="utf-8")

            with patch.object(inventario, "ARCHIVO", ruta):
                with self.assertRaisesRegex(ValueError, "lista de articulos"):
                    inventario.cargar_inventario()

            self.assertEqual(ruta.read_text(encoding="utf-8"), contenido_original)

    def test_guardar_y_cargar_conservan_datos(self):
        datos = [["A001", "Teclado", 5, 2]]

        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "inventario.json"

            with patch.object(inventario, "ARCHIVO", ruta):
                inventario.inventario = datos
                inventario.guardar_inventario()
                cargado = inventario.cargar_inventario()

            self.assertEqual(cargado, datos)
            self.assertEqual(json.loads(ruta.read_text(encoding="utf-8")), datos)

    def test_salida_invalida_no_cambia_stock_ni_guarda(self):
        for cantidad in ("abc", "0", "-2", "6"):
            with self.subTest(cantidad=cantidad):
                inventario.inventario = [["A001", "Teclado", 5, 2]]
                salida = io.StringIO()

                with patch("builtins.input", side_effect=[" a001 ", cantidad]):
                    with patch.object(inventario, "guardar_inventario") as guardar:
                        with contextlib.redirect_stdout(salida):
                            inventario.registrar_salida()

                self.assertEqual(inventario.inventario[0][2], 5)
                guardar.assert_not_called()

    def test_salida_valida_normaliza_codigo_y_guarda(self):
        inventario.inventario = [["A001", "Teclado", 5, 2]]

        with patch("builtins.input", side_effect=[" a001 ", "3"]):
            with patch.object(inventario, "guardar_inventario") as guardar:
                with contextlib.redirect_stdout(io.StringIO()):
                    inventario.registrar_salida()

        self.assertEqual(inventario.inventario[0][2], 2)
        guardar.assert_called_once_with()

    def test_codigo_duplicado_con_espacios_no_se_registra(self):
        inventario.inventario = [["A001", "Teclado", 5, 2]]

        with patch("builtins.input", return_value=" a001 "):
            with patch.object(inventario, "guardar_inventario") as guardar:
                with contextlib.redirect_stdout(io.StringIO()):
                    inventario.registrar_articulo()

        self.assertEqual(len(inventario.inventario), 1)
        guardar.assert_not_called()

    def test_main_carga_y_guarda_al_salir(self):
        datos = [["A001", "Teclado", 5, 2]]

        with tempfile.TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "inventario.json"
            ruta.write_text(json.dumps(datos), encoding="utf-8")

            with patch.object(inventario, "ARCHIVO", ruta):
                with patch("builtins.input", return_value="0"):
                    with contextlib.redirect_stdout(io.StringIO()) as salida:
                        inventario.main()

            self.assertIn("Gracias por utilizar el sistema", salida.getvalue())
            self.assertEqual(json.loads(ruta.read_text(encoding="utf-8")), datos)


if __name__ == "__main__":
    unittest.main()
