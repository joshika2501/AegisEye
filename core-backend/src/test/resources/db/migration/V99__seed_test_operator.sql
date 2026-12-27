-- Test-only migration: create a usable operator for integration tests.
-- This file lives under src/test/resources and is never applied in production.
-- Password: test-operator-pass (acceptable in test-only context)
UPDATE users
SET password_hash = '$2b$10$UnxAfHDV69I6SLK.BqE0EeQ54FSmhnMBOC5NiWvTwUrquHLFWo9sC'
WHERE username = 'operator@aegissight.local';
