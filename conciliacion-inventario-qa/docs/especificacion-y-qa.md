# Especificación funcional y pruebas QA

**Versión 1.0 · Caso de portfolio · Datos sintéticos**

## Alcance y supuestos

Se concilia un único corte con una ronda de conteo del mismo alcance. La clave es centro + almacén + material. Se espera una fila consolidada por clave en cada entrada. Un duplicado es una excepción que requiere aclarar el origen. Las cantidades se comparan en la misma unidad, con tolerancia cero. Un conteo físico debe ser no negativo. Se admite stock teórico negativo como entrada. La conversión de unidades, la consolidación por lote y la contabilización quedan fuera del alcance.

## Reglas funcionales

El orden de la tabla define la prioridad cuando aplica más de una regla.

| ID | Condición | Estado | Motivo y resultado |
|---|---|---|---|
| RF-01 | Más de una fila de stock o de conteo para la clave | REQUIERE_REVISION | DUPLICADO. Sin diferencia calculada |
| RF-02 | Hay conteo y falta la fila de stock | REQUIERE_REVISION | SIN_STOCK. Sin diferencia calculada |
| RF-03 | Hay stock y falta la fila de conteo | SIN_CONTEO | CONTEO_AUSENTE. Sin diferencia calculada |
| RF-04 | Stock y conteo tienen distintas unidades | REQUIERE_REVISION | UNIDAD_DISTINTA. Sin diferencia calculada |
| RF-05 | Stock y conteo son comparables | CUADRA o DIFERENCIA | Conteo − stock. Motivo COINCIDE, FALTANTE o SOBRANTE |
| RF-06 | CSV inválido o cantidad de conteo negativa | Error de entrada | Rechazar el archivo antes de generar el reporte |

La salida conserva una fila por clave del conjunto de ambas entradas. Un campo de cantidad vacío representa un valor ausente o ambiguo. El valor 0 representa una cantidad registrada.

## Matriz QA

Cada fila de negocio se contrasta de extremo a extremo con el CSV esperado, incluyendo claves, unidades, cantidades, motivo, estado y diferencia. Los casos de entrada inválida usan archivos temporales.

| Caso | Regla | Dato de prueba | Esperado |
|---|---|---|---|
| CP-01 | RF-05 | C01/A01/M001 | CUADRA, diferencia 0 |
| CP-02 | RF-05 | C01/A01/M002 | FALTANTE, −2 UN |
| CP-03 | RF-05 | C01/A01/M003, conteo en cero | FALTANTE, −10 UN |
| CP-04 | RF-03 | C01/A01/M004, conteo ausente | SIN_CONTEO, diferencia vacía |
| CP-05 | RF-05 | C01/A01/M005 | SOBRANTE, +0.125 KG |
| CP-06 | RF-04 | C01/A01/M006, UN frente a CAJ | REQUIERE_REVISION, sin diferencia |
| CP-07 | RF-01 | C01/A01/M007, dos conteos | REQUIERE_REVISION, sin consolidar |
| CP-08 | RF-02 | C01/A01/M008, sin fila de stock | REQUIERE_REVISION, sin diferencia |
| CP-09 | RF-05 | C01/A01/M009, 0.3 − 0.1 | SOBRANTE, exactamente +0.2 KG |
| CP-10 | RF-05 | C01/A02/M001 y C02/A01/M001 | Claves independientes, −3 UN y 0 UN |
| CP-11 | RF-06 | Conteo vacío, negativo, con cuatro decimales o alfabético | Cuatro variantes rechazadas con referencia a la fila |

**Criterio de aceptación.** El resultado observado coincide con el esperado para las 11 claves y se rechazan las cuatro variantes inválidas. La evidencia de la demo es el CSV generado por la ejecución local.
