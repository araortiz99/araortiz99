WITH stock_por_clave AS (
    SELECT centro, almacen, material, COUNT(*) AS filas,
           MIN(unidad) AS unidad, MIN(cantidad) AS cantidad
    FROM stock GROUP BY centro, almacen, material
),
conteo_por_clave AS (
    SELECT centro, almacen, material, COUNT(*) AS filas,
           MIN(unidad) AS unidad, MIN(cantidad) AS cantidad
    FROM conteo GROUP BY centro, almacen, material
),
claves AS (
    SELECT centro, almacen, material FROM stock_por_clave
    UNION
    SELECT centro, almacen, material FROM conteo_por_clave
),
diagnostico AS (
    SELECT k.*,
           CASE WHEN s.filas = 1 THEN s.unidad END AS unidad_stock,
           CASE WHEN c.filas = 1 THEN c.unidad END AS unidad_conteo,
           CASE WHEN s.filas = 1 THEN s.cantidad END AS stock,
           CASE WHEN c.filas = 1 THEN c.cantidad END AS conteo,
           CASE
               WHEN s.filas > 1 OR c.filas > 1 THEN 'DUPLICADO'
               WHEN s.filas IS NULL THEN 'SIN_STOCK'
               WHEN c.filas IS NULL THEN 'CONTEO_AUSENTE'
               WHEN s.unidad <> c.unidad THEN 'UNIDAD_DISTINTA'
               WHEN c.cantidad = s.cantidad THEN 'COINCIDE'
               WHEN c.cantidad < s.cantidad THEN 'FALTANTE'
               ELSE 'SOBRANTE'
           END AS motivo
    FROM claves k
    LEFT JOIN stock_por_clave s USING (centro, almacen, material)
    LEFT JOIN conteo_por_clave c USING (centro, almacen, material)
)
SELECT *,
       CASE motivo
           WHEN 'COINCIDE' THEN 'CUADRA'
           WHEN 'FALTANTE' THEN 'DIFERENCIA'
           WHEN 'SOBRANTE' THEN 'DIFERENCIA'
           WHEN 'CONTEO_AUSENTE' THEN 'SIN_CONTEO'
           ELSE 'REQUIERE_REVISION'
       END AS estado,
       CASE WHEN motivo IN ('COINCIDE', 'FALTANTE', 'SOBRANTE')
            THEN conteo - stock END AS diferencia
FROM diagnostico
ORDER BY centro, almacen, material;
