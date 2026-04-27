-- ============================================================
-- PhonePe Pulse – Database Schema
-- Run this ONCE before executing the Python pipeline.
-- Compatible with MySQL 8+ and PostgreSQL 13+
-- ============================================================

CREATE DATABASE IF NOT EXISTS phonepe_pulse
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE phonepe_pulse;

-- ────────────────────────────────────────────────────────────
-- AGGREGATED TABLES
-- ────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS aggregated_transaction (
    id                  BIGINT AUTO_INCREMENT PRIMARY KEY,
    state               VARCHAR(100)   NOT NULL,
    year                SMALLINT       NOT NULL,
    quarter             TINYINT        NOT NULL,
    transaction_type    VARCHAR(120)   NOT NULL,
    transaction_count   BIGINT         NOT NULL DEFAULT 0,
    transaction_amount  DECIMAL(20, 2) NOT NULL DEFAULT 0.00,
    INDEX idx_agg_txn_state_year (state, year),
    INDEX idx_agg_txn_type       (transaction_type)
);

CREATE TABLE IF NOT EXISTS aggregated_user (
    id           BIGINT AUTO_INCREMENT PRIMARY KEY,
    state        VARCHAR(100)   NOT NULL,
    year         SMALLINT       NOT NULL,
    quarter      TINYINT        NOT NULL,
    brand        VARCHAR(120)   NOT NULL,
    user_count   BIGINT         NOT NULL DEFAULT 0,
    percentage   DECIMAL(8, 4)  NOT NULL DEFAULT 0.00,
    INDEX idx_agg_usr_state_year (state, year),
    INDEX idx_agg_usr_brand      (brand)
);

CREATE TABLE IF NOT EXISTS aggregated_insurance (
    id                BIGINT AUTO_INCREMENT PRIMARY KEY,
    state             VARCHAR(100)   NOT NULL,
    year              SMALLINT       NOT NULL,
    quarter           TINYINT        NOT NULL,
    insurance_count   BIGINT         NOT NULL DEFAULT 0,
    insurance_amount  DECIMAL(20, 2) NOT NULL DEFAULT 0.00,
    INDEX idx_agg_ins_state_year (state, year)
);

-- ────────────────────────────────────────────────────────────
-- MAP TABLES  (district-level granularity)
-- ────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS map_transaction (
    id                  BIGINT AUTO_INCREMENT PRIMARY KEY,
    state               VARCHAR(100)   NOT NULL,
    year                SMALLINT       NOT NULL,
    quarter             TINYINT        NOT NULL,
    district            VARCHAR(150)   NOT NULL,
    transaction_count   BIGINT         NOT NULL DEFAULT 0,
    transaction_amount  DECIMAL(20, 2) NOT NULL DEFAULT 0.00,
    INDEX idx_map_txn_state      (state),
    INDEX idx_map_txn_district   (district)
);

CREATE TABLE IF NOT EXISTS map_user (
    id             BIGINT AUTO_INCREMENT PRIMARY KEY,
    state          VARCHAR(100)  NOT NULL,
    year           SMALLINT      NOT NULL,
    quarter        TINYINT       NOT NULL,
    district       VARCHAR(150)  NOT NULL,
    registered_users BIGINT      NOT NULL DEFAULT 0,
    app_opens      BIGINT        NOT NULL DEFAULT 0,
    INDEX idx_map_usr_state (state),
    INDEX idx_map_usr_dist  (district)
);

CREATE TABLE IF NOT EXISTS map_insurance (
    id               BIGINT AUTO_INCREMENT PRIMARY KEY,
    state            VARCHAR(100)   NOT NULL,
    year             SMALLINT       NOT NULL,
    quarter          TINYINT        NOT NULL,
    district         VARCHAR(150)   NOT NULL,
    insurance_count  BIGINT         NOT NULL DEFAULT 0,
    insurance_amount DECIMAL(20, 2) NOT NULL DEFAULT 0.00,
    INDEX idx_map_ins_state (state)
);

-- ────────────────────────────────────────────────────────────
-- TOP TABLES  (pincode / district rankings)
-- ────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS top_transaction (
    id                  BIGINT AUTO_INCREMENT PRIMARY KEY,
    state               VARCHAR(100)   NOT NULL,
    year                SMALLINT       NOT NULL,
    quarter             TINYINT        NOT NULL,
    entity_type         VARCHAR(20)    NOT NULL COMMENT 'districts or pincodes',
    entity_name         VARCHAR(150)   NOT NULL,
    transaction_count   BIGINT         NOT NULL DEFAULT 0,
    transaction_amount  DECIMAL(20, 2) NOT NULL DEFAULT 0.00,
    INDEX idx_top_txn_state  (state),
    INDEX idx_top_txn_entity (entity_type, entity_name)
);

CREATE TABLE IF NOT EXISTS top_user (
    id               BIGINT AUTO_INCREMENT PRIMARY KEY,
    state            VARCHAR(100)  NOT NULL,
    year             SMALLINT      NOT NULL,
    quarter          TINYINT       NOT NULL,
    entity_type      VARCHAR(20)   NOT NULL,
    entity_name      VARCHAR(150)  NOT NULL,
    registered_users BIGINT        NOT NULL DEFAULT 0,
    INDEX idx_top_usr_state (state)
);

CREATE TABLE IF NOT EXISTS top_insurance (
    id               BIGINT AUTO_INCREMENT PRIMARY KEY,
    state            VARCHAR(100)   NOT NULL,
    year             SMALLINT       NOT NULL,
    quarter          TINYINT        NOT NULL,
    entity_type      VARCHAR(20)    NOT NULL,
    entity_name      VARCHAR(150)   NOT NULL,
    insurance_count  BIGINT         NOT NULL DEFAULT 0,
    insurance_amount DECIMAL(20, 2) NOT NULL DEFAULT 0.00,
    INDEX idx_top_ins_state (state)
);
