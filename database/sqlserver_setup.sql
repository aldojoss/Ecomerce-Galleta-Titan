IF DB_ID('TitanMarket') IS NULL
BEGIN
    CREATE DATABASE TitanMarket;
END
GO

USE TitanMarket;
GO

IF OBJECT_ID('dbo.preorders', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.preorders (
        order_id NVARCHAR(32) NOT NULL PRIMARY KEY,
        created_at NVARCHAR(40) NOT NULL,
        customer_name NVARCHAR(160) NOT NULL,
        phone NVARCHAR(40) NOT NULL,
        email NVARCHAR(160) NULL,
        product_id NVARCHAR(80) NOT NULL,
        product_name NVARCHAR(120) NOT NULL,
        quantity INT NOT NULL,
        channel NVARCHAR(120) NULL,
        payment_method NVARCHAR(80) NULL,
        notes NVARCHAR(MAX) NULL,
        estimated_total DECIMAL(10, 2) NOT NULL
    );
END
GO

SELECT TOP 30 *
FROM dbo.preorders
ORDER BY created_at DESC;
GO
