-- FinTrack: isolated MySQL integration-test schema.
-- Run after schema.sql and after creating the expense_user account.
-- These statements do not copy or delete production records.

CREATE DATABASE IF NOT EXISTS expense_management_test
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS expense_management_test.expenses
    LIKE expense_management.expenses;

GRANT SELECT, INSERT, UPDATE, DELETE
ON expense_management_test.* TO 'expense_user'@'localhost';

-- SHOW TABLES FROM expense_management_test;
