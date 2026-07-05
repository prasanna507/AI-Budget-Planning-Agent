-- AI Budget Planning Agent — MySQL Database Schema
-- Run this to create the database manually, or let SQLAlchemy auto-create tables.

CREATE DATABASE IF NOT EXISTS budget_planner CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE budget_planner;

-- ── Users table ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    email           VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email)
);

-- ── User Profiles table ───────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS user_profiles (
    id                      INT AUTO_INCREMENT PRIMARY KEY,
    user_id                 INT NOT NULL UNIQUE,
    name                    VARCHAR(100) NOT NULL,
    age                     INT NOT NULL,
    occupation              VARCHAR(100) NOT NULL,
    monthly_income          DECIMAL(12,2) NOT NULL,
    fixed_expenses          DECIMAL(12,2) DEFAULT 0.00,
    variable_expenses       DECIMAL(12,2) DEFAULT 0.00,
    existing_savings        DECIMAL(12,2) DEFAULT 0.00,
    total_debt              DECIMAL(12,2) DEFAULT 0.00,
    financial_goal          VARCHAR(255),
    goal_amount             DECIMAL(12,2),
    goal_timeframe_months   INT,
    expense_details         TEXT,
    created_at              DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at              DATETIME ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ── Budgets table ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS budgets (
    id                      INT AUTO_INCREMENT PRIMARY KEY,
    user_id                 INT NOT NULL,
    ai_response             TEXT NOT NULL,
    health_score            DECIMAL(5,2),
    monthly_savings_target  DECIMAL(12,2),
    goal_completion_months  INT,
    budget_breakdown        TEXT,
    recommendations         TEXT,
    expense_categories      TEXT,
    month_year              VARCHAR(20),
    created_at              DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at)
);
