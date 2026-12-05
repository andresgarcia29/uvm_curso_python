-- 1. Evolución anual del precio promedio del catálogo.
-- LAG toma el promedio del año anterior para calcular el cambio porcentual;
-- comparar MXN contra USD separa el cambio de precio del efecto del dólar.
WITH anual AS (
    SELECT strftime('%Y', modified_at) AS anio,
           AVG(price_mxn) AS mxn,
           AVG(price_usd) AS usd
    FROM price
    GROUP BY anio
)
SELECT anio,
       ROUND(mxn, 2) AS promedio_mxn,
       ROUND(100 * (mxn / LAG(mxn) OVER (ORDER BY anio) - 1), 2) AS cambio_mxn_pct,
       ROUND(usd, 2) AS promedio_usd,
       ROUND(100 * (usd / LAG(usd) OVER (ORDER BY anio) - 1), 2) AS cambio_usd_pct
FROM anual
ORDER BY anio;


-- 2. Los 10 productos que más subieron en pesos entre el primer y el último mes.
-- Se une la tabla price consigo misma: una fila para el precio inicial
-- y otra para el final de cada producto.
WITH limites AS (
    SELECT MIN(modified_at) AS primero, MAX(modified_at) AS ultimo FROM price
)
SELECT p.name AS producto,
       ini.price_mxn AS precio_inicial,
       fin.price_mxn AS precio_final,
       ROUND(100 * (fin.price_mxn / ini.price_mxn - 1), 2) AS cambio_pct
FROM limites l
JOIN price ini ON ini.modified_at = l.primero
JOIN price fin ON fin.modified_at = l.ultimo AND fin.product_id = ini.product_id
JOIN product p ON p.id = ini.product_id
ORDER BY cambio_pct DESC
LIMIT 10;


-- 3. Precio promedio y volatilidad por marca (la primera palabra del nombre).
-- La volatilidad es el cambio mensual promedio en valor absoluto:
-- mientras más alto, menos estable es el precio de la marca.
WITH mensual AS (
    SELECT product_id,
           price_mxn,
           ABS(price_mxn / LAG(price_mxn) OVER (
               PARTITION BY product_id ORDER BY modified_at
           ) - 1) AS cambio
    FROM price
)
SELECT substr(p.name, 1, instr(p.name || ' ', ' ') - 1) AS marca,
       COUNT(DISTINCT p.id) AS productos,
       ROUND(AVG(m.price_mxn), 2) AS promedio_mxn,
       ROUND(100 * AVG(m.cambio), 2) AS volatilidad_mensual_pct
FROM mensual m
JOIN product p ON p.id = m.product_id
GROUP BY marca
ORDER BY promedio_mxn DESC;
