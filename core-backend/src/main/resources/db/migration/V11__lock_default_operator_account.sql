-- Disable the insecure default operator account seeded in V7/V8.
-- The BCrypt hash is replaced with a marker value that cannot match
-- any password input, effectively locking the account.
--
-- To create a usable operator account for deployment, add a new
-- Flyway migration (V12+) that either:
--   1. Updates this user's password_hash to a strong BCrypt hash, or
--   2. Inserts a new admin user with a strong password.
--
-- Do NOT put a real password in a migration file.

UPDATE users
SET password_hash = '!!LOCKED_ACCOUNT_ROTATE_BEFORE_DEPLOY!!'
WHERE username = 'operator@aegissight.local';
