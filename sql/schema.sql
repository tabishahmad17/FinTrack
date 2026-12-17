-- FinTrack: run as a MySQL administrator.
-- Creates only missing objects; does not delete or overwrite existing expenses.
-- Requires MySQL 8.0.16+ for enforced CHECK constraints.

CREATE DATABASE IF NOT EXISTS expense_management
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS expense_management.expenses (
    id VARCHAR(36) PRIMARY KEY,
    expense_date DATE NOT NULL,
    category VARCHAR(100) NOT NULL,
    description VARCHAR(255),
    amount DECIMAL(12,2) NOT NULL,
    CHECK (amount > 0)
) ENGINE=InnoDB;

-- Create the local application user if needed (replace the placeholder privately).
-- CREATE USER 'expense_user'@'localhost' IDENTIFIED BY 'REPLACE_WITH_STRONG_PASSWORD';
-- GRANT SELECT, INSERT, UPDATE, DELETE
-- ON expense_management.* TO 'expense_user'@'localhost';

-- Verify:
-- SHOW CREATE TABLE expense_management.expenses;
