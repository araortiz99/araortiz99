# Conciliación de inventario retail

Caso de portfolio de QA funcional · SQL · SAP MM

## Problema de negocio

Control de Inventarios recibe un corte de stock y un conteo físico. Antes de revisar diferencias necesita saber qué posiciones son comparables y cuáles requieren completar o corregir datos. El caso central distingue un conteo registrado de cero de una posición todavía sin conteo.

| Stock | Conteo | Estado | Diferencia | Acción funcional |
|---:|---:|---|---:|---|
| 10 UN | 0 UN | DIFERENCIA | −10 UN | Investigar el faltante |
| 10 UN | Ausente | SIN_CONTEO | — | Completar el conteo |

La conciliación usa datos sintéticos y reglas de una simulación inspirada en SAP MM. La salida sirve para revisión y el alcance termina antes de la contabilización.

## Demo

Requiere Python 3.10 o posterior. Usa SQLite de la biblioteca estándar.

```bash
python3 conciliar.py --salida resultado.csv
python3 -m unittest discover -s tests -v
```

La demo genera un CSV con 11 claves. Para una segunda ejecución elegí otro nombre de salida o mové el CSV anterior. Para usar otros datos, indicá `--stock archivo.csv --conteo archivo.csv`.

## Cómo revisar el trabajo

- [Especificación y matriz QA](docs/especificacion-y-qa.md) con reglas, datos de prueba y resultados esperados.
- [Consulta SQL](sql/reconciliar.sql) con clasificación y cálculo de diferencias.
- [Resultado de la demo](docs/resultado-demo.csv) y [resultado esperado](tests/esperado.csv).
- [Pruebas automatizadas](tests/test_conciliar.py) con comparación de filas completas y validación de entradas.

Cada entrada usa CSV UTF-8 con encabezado `centro,almacen,material,unidad,cantidad`. Los identificadores se conservan como texto. Las cantidades aceptan punto decimal y hasta tres decimales. Python convierte las cantidades a milésimas enteras y SQLite calcula con enteros para conservar la precisión.
