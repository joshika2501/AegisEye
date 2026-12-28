-- Disable the insecure default operator account seeded in V7/V8.
-- The BCrypt hash is replaced with a marker value that cannot match
-- any password input, effectively locking the account.
--
-- The application can replace this marker at startup when both
-- BOOTSTRAP_OPERATOR_USERNAME and BOOTSTRAP_OPERATOR_PASSWORD are configured.
-- No real password belongs in a migration file.

UPDATE users
SET password_hash = '!!LOCKED_ACCOUNT_ROTATE_BEFORE_DEPLOY!!'
WHERE username = 'operator@aegissight.local';
