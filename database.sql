USE vehicle_care_db;

SELECT id, fullName, email, created_at 
FROM users;


SELECT id, fullName, email, phone, vehicle, serviceType, preferredDate, preferredTime, created_at 
FROM bookings 
ORDER BY preferredDate ASC;



-- Select the database
USE vehicle_care_db;

-- See everyone who signed up
SELECT * FROM users;

-- See all current bookings
SELECT * FROM bookings;