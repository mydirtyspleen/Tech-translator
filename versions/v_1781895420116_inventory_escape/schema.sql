-- Inventory Database Table Schema
CREATE TABLE warehouse_items (
  id VARCHAR(64) PRIMARY KEY,
  sku VARCHAR(128) UNIQUE NOT NULL,
  title VARCHAR(256) NOT NULL,
  description TEXT,
  quantity INT DEFAULT 0,
  unit_price DECIMAL(10, 2) NOT NULL,
  location_aisle VARCHAR(32),
  last_audited TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_items_sku ON warehouse_items(sku);
CREATE INDEX idx_items_location ON warehouse_items(location_aisle);