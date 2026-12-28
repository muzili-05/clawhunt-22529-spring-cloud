CREATE TABLE IF NOT EXISTS reservations (
  id VARCHAR(36) PRIMARY KEY,
  device_id VARCHAR(64) NOT NULL,
  booking_date DATE NOT NULL,
  slot VARCHAR(5) NOT NULL,
  CONSTRAINT uq_device_slot UNIQUE (device_id, booking_date, slot)
);
