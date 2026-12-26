CREATE DATABASE IF NOT EXISTS BANKING_DW;
USE DATABASE BANKING_DW;

CREATE SCHEMA IF NOT EXISTS RAW;
CREATE SCHEMA IF NOT EXISTS BRONZE;
CREATE SCHEMA IF NOT EXISTS SILVER;
CREATE SCHEMA IF NOT EXISTS GOLD;
CREATE SCHEMA IF NOT EXISTS AUDIT;

CREATE TABLE IF NOT EXISTS SILVER.SILVER_TRANSACTIONS (
    transaction_id     STRING PRIMARY KEY,
    customer_id        STRING,
    account_id         STRING,
    transaction_date   TIMESTAMP_NTZ,
    transaction_type   STRING,
    payment_channel    STRING,
    transaction_amount NUMBER(18, 2),
    currency           STRING,
    transaction_status STRING,
    source_system      STRING,
    loaded_at          TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

CREATE TABLE IF NOT EXISTS GOLD.GOLD_DAILY_TRANSACTIONS (
    transaction_date    DATE,
    total_transactions  NUMBER,
    total_amount        NUMBER(18, 2),
    failed_transactions NUMBER
);

CREATE TABLE IF NOT EXISTS GOLD.GOLD_PAYMENT_CHANNEL_SUMMARY (
    payment_channel    STRING,
    total_transactions NUMBER,
    total_amount       NUMBER(18, 2)
);

CREATE TABLE IF NOT EXISTS GOLD.GOLD_SUSPICIOUS_TRANSACTIONS (
    transaction_id       STRING,
    customer_id          STRING,
    transaction_amount   NUMBER(18, 2),
    fraud_rule_triggered STRING,
    risk_level           STRING,
    review_status        STRING DEFAULT 'PENDING',
    detection_date       TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

CREATE TABLE IF NOT EXISTS AUDIT.DATA_INGESTION_LOG (
    ingestion_id     STRING,
    source_system    STRING,
    file_name        STRING,
    records_received NUMBER,
    records_loaded   NUMBER,
    records_failed   NUMBER,
    start_time       TIMESTAMP_NTZ,
    end_time         TIMESTAMP_NTZ,
    status           STRING
);

CREATE TABLE IF NOT EXISTS AUDIT.PIPELINE_EXECUTION_LOG (
    execution_id  STRING,
    pipeline_name STRING,
    stage_name    STRING,
    start_time    TIMESTAMP_NTZ,
    end_time      TIMESTAMP_NTZ,
    status        STRING,
    error_message STRING
);
