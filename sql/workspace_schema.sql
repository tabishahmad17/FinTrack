CREATE DATABASE IF NOT EXISTS fintrack_workspace;

USE fintrack_workspace;

CREATE TABLE IF NOT EXISTS users (
    user_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(254) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS user_expenses (

    id VARCHAR(36) PRIMARY KEY,

    user_id BIGINT UNSIGNED NOT NULL,

    expense_date DATE NOT NULL,

    category VARCHAR(100) NOT NULL,

    description VARCHAR(255) NOT NULL DEFAULT '',

    amount DECIMAL(12,2) NOT NULL CHECK (amount > 0),

    FOREIGN KEY (user_id)
        REFERENCES users(user_id),

    INDEX idx_user_date (user_id, expense_date)
);
CREATE TABLE IF NOT EXISTS user_budgets (

    user_id BIGINT UNSIGNED NOT NULL,

    budget_month DATE NOT NULL,

    amount DECIMAL(12,2) NOT NULL CHECK (amount > 0),

    CHECK (DAYOFMONTH(budget_month) = 1),

    PRIMARY KEY (user_id, budget_month),

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
);


CREATE TABLE IF NOT EXISTS auth_sessions (
    token_hash BINARY(32) PRIMARY KEY,
    user_id BIGINT UNSIGNED NOT NULL,
    created_at DATETIME NOT NULL,
    expires_at DATETIME NOT NULL,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id),

    INDEX idx_auth_user (user_id, expires_at)
);


CREATE TABLE IF NOT EXISTS auth_rate_limits (
    bucket_key BINARY(32) NOT NULL,
    window_start BIGINT UNSIGNED NOT NULL,
    attempts INT UNSIGNED NOT NULL,

    PRIMARY KEY (bucket_key, window_start),

    INDEX idx_window_start (window_start)
);



CREATE TABLE IF NOT EXISTS email_verifications (

    email VARCHAR(254) PRIMARY KEY,

    token_hash BINARY(32) NOT NULL,

    created_at DATETIME NOT NULL,

    expires_at DATETIME NOT NULL,

     failed_attempts INT UNSIGNED NOT NULL DEFAULT 0,

    INDEX idx_verification_expiry (expires_at)
);