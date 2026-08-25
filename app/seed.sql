-- Demo data. Login with demo / demo1234
INSERT INTO users (username, password_hash) VALUES
('demo', 'scrypt:32768:8:1$zhhOC694yu9wOuZe$4535744969716dccef154da9150413f88cbf9858b284c0de8e17b6898e55601ad57d7ee8ecbf21bb305e1a41e23dc237a1ef590c9fd1084b31c8cd1d135b094d');

INSERT INTO categories (name) VALUES
('Keyboards'), ('Monitors'), ('Cables'), ('Storage');

INSERT INTO suppliers (name, email, phone) VALUES
('Iberia Components', 'sales@iberia-components.example', '+351 210 000 111'),
('NorthPeripherals', 'orders@northperipherals.example', '+351 220 000 222');

INSERT INTO products (sku, name, description, unit_price, quantity, reorder_level, category_id, supplier_id) VALUES
('KB-1001', 'Mechanical Keyboard 75%', 'Hot-swap switches, PT layout', 89.90, 14, 5, 1, 1),
('KB-1002', 'Wireless Keyboard Slim',  'Bluetooth + 2.4GHz dongle',    45.50,  3, 6, 1, 2),
('MN-2001', 'Monitor 24" IPS',         '1080p, 75Hz',                 139.00,  7, 3, 2, 1),
('MN-2002', 'Monitor 27" QHD',         '1440p, height adjustable',    249.00,  2, 4, 2, 1),
('CB-3001', 'USB-C Cable 2m',          'Braided, 100W',                12.90, 60, 20, 3, 2),
('CB-3002', 'HDMI Cable 3m',           '4K 60Hz',                       9.50,  8, 15, 3, 2),
('ST-4001', 'SSD 1TB NVMe',            'PCIe 3.0',                     74.00, 11, 5, 4, 1);

INSERT INTO stock_movements (product_id, user_id, change, reason) VALUES
(1, 1, 20, 'Initial delivery'),
(1, 1, -6, 'Sale'),
(2, 1, 10, 'Initial delivery'),
(2, 1, -7, 'Sale'),
(4, 1,  5, 'Initial delivery'),
(4, 1, -3, 'Sale');
