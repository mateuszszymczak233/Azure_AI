SELECT *
FROM dbo.sprzedaz;

SELECT product, SUM(quantity) licba_sztuk, SUM(quantity * price) Wartosc_sprzedazy FROM dbo.sprzedaz
GROUP BY product
ORDER by Wartosc_sprzedazy DESC;

SELECT TOP 1
    product,
    price
FROM dbo.sprzedaz
ORDER BY price DESC;

SELECT TOP 1
    product,
    price
FROM dbo.sprzedaz
ORDER BY price ASC;

SELECT product FROM dbo.sprzedaz
WHERE quantity >=3

SELECT YEAR(sale_date) AS rok,
    MONTH(sale_date) AS miesiac,
    SUM(quantity * price) Wartosc FROM dbo.sprzedaz
GROUP BY YEAR(sale_date), MONTH(sale_date)
ORDER by Wartosc DESC;

SELECT
    product,
    SUM(quantity * price) AS wartosc_sprzedazy,
    RANK() OVER (ORDER BY SUM(quantity * price) DESC) AS ranking
FROM dbo.sprzedaz
GROUP BY product
ORDER BY ranking;