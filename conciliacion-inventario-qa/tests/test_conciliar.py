import csv
import tempfile
import unittest
from pathlib import Path

from conciliar import RAIZ, conciliar


class ConciliacionFuncional(unittest.TestCase):
    def test_matriz_de_resultados_esperados(self):
        resultado = conciliar(RAIZ / "data/stock.csv", RAIZ / "data/conteo.csv")
        with (RAIZ / "tests/esperado.csv").open(encoding="utf-8", newline="") as archivo:
            esperado = list(csv.DictReader(archivo))
        self.assertEqual(len(resultado), len(esperado))
        for observado, previsto in zip(resultado, esperado):
            with self.subTest(clave=tuple(previsto[campo] for campo in ("centro", "almacen", "material"))):
                normalizado = {campo: valor or "" for campo, valor in observado.items()}
                self.assertEqual(normalizado, previsto)

    def test_rechaza_conteo_invalido(self):
        with tempfile.TemporaryDirectory() as carpeta:
            conteo = Path(carpeta) / "conteo.csv"
            for cantidad in ("", "-1", "0.0001", "abc"):
                with self.subTest(cantidad=cantidad):
                    conteo.write_text(
                        f"centro,almacen,material,unidad,cantidad\nC01,A01,M001,UN,{cantidad}\n",
                        encoding="utf-8",
                    )
                    with self.assertRaisesRegex(ValueError, r"conteo.csv:2"):
                        conciliar(RAIZ / "data/stock.csv", conteo)
