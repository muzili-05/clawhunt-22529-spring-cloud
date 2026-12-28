INSERT INTO reservations (id, device_id, booking_date, slot)
SELECT 'seed-microscope-01','microscope-01',DATE '2030-05-10','09:00'
WHERE NOT EXISTS (SELECT 1 FROM reservations WHERE device_id='microscope-01' AND booking_date=DATE '2030-05-10' AND slot='09:00');
