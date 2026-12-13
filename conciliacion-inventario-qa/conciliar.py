"""Conciliación de un corte de stock con una ronda de conteo."""
import argparse
import csv
import re
import sqlite3
from decimal import Decimal
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
COLUMNAS = ("centro", "almacen", "material", "unidad", "cantidad")
SALIDA = (
    "centro", "almacen", "material", "unidad_stock", "unidad_conteo",
    "stock", "conteo", "motivo", "estado", "diferencia",
)
CANTIDADES = {"stock", "conteo", "diferencia"}


def leer_csv(ruta, permite_negativos):
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo, strict=True)
        if tuple(lector.fieldnames or ()) != COLUMNAS:
            raise ValueError(f"{ruta.name}: encabezado esperado: {', '.join(COLUMNAS)}")
        for fila in lector:
            datos = [fila.get(columna) for columna in COLUMNAS]
            if None in fila or any(valor is None or not valor.strip() for valor in datos):
                raise ValueError(f"{ruta.name}:{lector.line_num}: fila incompleta o columnas extra")
            centro, almacen, material, unidad, cantidad = (valor.strip() for valor in datos)
            if not re.fullmatch(r"-?[0-9]{1,12}(?:\.[0-9]{1,3})?", cantidad):
                raise ValueError(f"{ruta.name}:{lector.line_num}: cantidad inválida")
            milesimas = int(Decimal(cantidad) * 1000)
            if milesimas < 0 and not permite_negativos:
                raise ValueError(f"{ruta.name}:{lector.line_num}: conteo negativo")
            yield centro, almacen, material, unidad.upper(), milesimas


def conciliar(stock, conteo):
    conexion = sqlite3.connect(":memory:")
    try:
        conexion.row_factory = sqlite3.Row
        for tabla, ruta in (("stock", stock), ("conteo", conteo)):
            conexion.execute(
                f"CREATE TABLE {tabla} (centro TEXT, almacen TEXT, material TEXT, "
                "unidad TEXT, cantidad INTEGER)"
            )
            conexion.executemany(
                f"INSERT INTO {tabla} VALUES (?, ?, ?, ?, ?)",
                leer_csv(ruta, permite_negativos=tabla == "stock"),
            )
        consulta = (RAIZ / "sql" / "reconciliar.sql").read_text(encoding="utf-8")
        return [
            {
                campo: formatear(fila[campo]) if campo in CANTIDADES else fila[campo]
                for campo in SALIDA
            }
            for fila in conexion.execute(consulta)
        ]
    finally:
        conexion.close()


def formatear(valor):
    if valor is None:
        return ""
    return format(Decimal(valor).scaleb(-3).normalize(), "f")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, default=RAIZ / "data" / "stock.csv")
    parser.add_argument("--conteo", type=Path, default=RAIZ / "data" / "conteo.csv")
    parser.add_argument("--salida", type=Path, default=Path("resultado.csv"))
    args = parser.parse_args()
    try:
        if args.salida.resolve() in {args.stock.resolve(), args.conteo.resolve()}:
            raise ValueError("la salida debe ser distinta de los archivos de entrada")
        resultado = conciliar(args.stock, args.conteo)
        with args.salida.open("x", encoding="utf-8", newline="") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=SALIDA)
            escritor.writeheader()
            escritor.writerows(resultado)
    except (ValueError, OSError, csv.Error) as error:
        parser.exit(1, f"Error: {error}\n")
    print(f"{len(resultado)} claves conciliadas. Resultado en {args.salida}")


if __name__ == "__main__":
    main()
