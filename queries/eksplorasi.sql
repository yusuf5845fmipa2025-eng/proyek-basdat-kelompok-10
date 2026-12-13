-- A. GROUND TRUTH DATABASE CLASSICMODELS
-- 1. Tes Koneksi SQLAlchemy
SELECT 1 AS status_koneksi;

-- 2. Ground Truth Fakta Pesananan (Graim : item per pesanan)
SELECT 
    SUM(od.quantityOrdered * od.priceEach) AS total_sales,
    SUM(od.quantityOrdered * (od.priceEach - p.buyPrice)) AS gross_profit,
    COUNT(DISTINCT o.orderNumber) AS total_orders_unik,
    COUNT(DISTINCT o.customerNumber) AS active_customers
FROM classicmodels.orderdetails od
JOIN classicmodels.orders o ON od.orderNumber = o.orderNumber
JOIN classicmodels.products p ON od.productCode = p.productCode;

-- 3. Ground Truth Fakta Pembayaran (Grain : cek pembayaran)
SELECT 
    SUM(amount) AS total_cash_received, COUNT(*) AS total_payment_transaction FROM classicmodels.payments;
    COUNT(*) AS total_payment_transaction
FROM classicmodels.payments;

-- B. GROUND TRUTH DATABASE EMPLOYEES
-- ground truth master karyawan & departement (Grain: emp_no & dept_no)
SELECT 
    COUNT(DISTINCT emp_no) AS total_karyawan_unik
FROM employees.employees;

SELECT
    COUNT(DISTINCT dept_no) AS total_departement_unik
FROM empployees.departments;

# Ground truth Gaji Aktif saat ini (Grain : emp_no pada to_date = '9999-01-01')
SELECT
    COUNT(DISTINCT emp_no) AS karyawan_aktif,
    SUM(salary) AS total_pengeluaran_gaji_aktif,
    AVG(salary) AS rata_rata_gaji_aktif
FROM employees.salaries
WHERE to_date ='9999-01-01';

