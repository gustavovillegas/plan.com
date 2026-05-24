-- Source schema tables (OLTP - pre-populated with mock customer-tariff and bolt-on data)

USE plancom_data;

-- Tariffs table
CREATE TABLE IF NOT EXISTS tariffs (
    tariff_id INT PRIMARY KEY AUTO_INCREMENT,
    tariff_name VARCHAR(100) NOT NULL,
    tariff_type VARCHAR(50) NOT NULL,  -- 'unlimited', 'fixed_data', 'fixed_voice', 'fixed_sms'
    monthly_fee DECIMAL(10, 2) NOT NULL,
    data_allowance_mb INT DEFAULT 0,
    voice_allowance_minutes INT DEFAULT 0,
    sms_allowance_count INT DEFAULT 0,
    data_overage_rate_per_mb DECIMAL(10, 4) DEFAULT 0,
    voice_overage_rate_per_minute DECIMAL(10, 4) DEFAULT 0,
    sms_overage_rate_per_sms DECIMAL(10, 4) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_tariff_type (tariff_type)
);

-- Bolt-ons table
CREATE TABLE IF NOT EXISTS bolt_ons (
    bolton_id INT PRIMARY KEY AUTO_INCREMENT,
    bolton_name VARCHAR(100) NOT NULL,
    bolton_type VARCHAR(50) NOT NULL,  -- 'data_booster', 'voice_pack', 'feature'
    additional_data_mb INT DEFAULT 0,
    additional_voice_minutes INT DEFAULT 0,
    additional_sms_count INT DEFAULT 0,
    monthly_charge DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Customers table
CREATE TABLE IF NOT EXISTS customers (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    msisdn VARCHAR(20) NOT NULL UNIQUE,
    tariff_id INT NOT NULL,
    account_status VARCHAR(20) NOT NULL,  -- 'active', 'suspended', 'cancelled'
    billing_cycle_start_day INT NOT NULL,  -- 1-28
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (tariff_id) REFERENCES tariffs(tariff_id),
    INDEX idx_msisdn (msisdn),
    INDEX idx_status (account_status),
    INDEX idx_tariff (tariff_id)
);

-- Customer bolt-ons junction table
CREATE TABLE IF NOT EXISTS customer_bolt_ons (
    customer_id INT NOT NULL,
    bolton_id INT NOT NULL,
    activation_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'active',  -- 'active', 'cancelled'
    PRIMARY KEY (customer_id, bolton_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (bolton_id) REFERENCES bolt_ons(bolton_id),
    INDEX idx_customer (customer_id),
    INDEX idx_bolton (bolton_id)
);

-- Cell towers table
CREATE TABLE IF NOT EXISTS cell_towers (
    tower_id VARCHAR(20) PRIMARY KEY,  -- e.g., "TOWER_1000"
    country VARCHAR(10) NOT NULL,  -- 'UK', 'EU', 'USA'
    region VARCHAR(100),  -- Optional: e.g., "London", "Paris", "New York"
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_country (country)
);

