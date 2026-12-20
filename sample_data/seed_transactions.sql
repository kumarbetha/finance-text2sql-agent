CREATE TABLE transactions (
  id INTEGER PRIMARY KEY,
  user_id TEXT NOT NULL,
  category TEXT NOT NULL,
  merchant TEXT NOT NULL,
  amount REAL NOT NULL,
  txn_date TEXT NOT NULL
);

INSERT INTO transactions (id, user_id, category, merchant, amount, txn_date) VALUES
  (1, 'user_a', 'Dining', 'Green Bowl Cafe', 24.50, '2026-11-02'),
  (2, 'user_a', 'Dining', 'Spice Garden', 55.50, '2026-11-09'),
  (3, 'user_a', 'Groceries', 'FreshMart', 142.00, '2026-11-12'),
  (4, 'user_a', 'Transport', 'Metro Pass', 60.00, '2026-11-15'),
  (5, 'user_b', 'Dining', 'Harbor Grill', 310.00, '2026-11-05'),
  (6, 'user_b', 'Rent', 'City Apartments', 1800.00, '2026-11-01');
