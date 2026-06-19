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

IF OBJECT_ID('dbo.contact_messages', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.contact_messages (
        message_id NVARCHAR(32) NOT NULL PRIMARY KEY,
        created_at NVARCHAR(40) NOT NULL,
        contact_name NVARCHAR(160) NOT NULL,
        contact_channel NVARCHAR(160) NOT NULL,
        message NVARCHAR(MAX) NOT NULL
    );
END
GO

SELECT TOP 30 *
FROM dbo.preorders
ORDER BY created_at DESC;
GO

SELECT TOP 30 *
FROM dbo.contact_messages
ORDER BY created_at DESC;
GO
