# Dev Environment Payloads

This directory contains environment-specific payloads for the **dev** environment.

## File Structure

```
dev/
├── user_payloads.json          # Comprehensive user payloads for all test scenarios
└── features/
    └── auth.json              # Authentication-specific payloads (simplified)
```

## Payload Files

### 1. `user_payloads.json`

Comprehensive payload file containing all test case scenarios for login testing.

#### Valid Credentials
- **`moneyfex_staff_user`** - Valid staff user for successful login
  ```json
  {
    "email": "Prabin.shrestha@np.technofex.com",
    "staffCode": "93057",
    "password": "Prabin@123"
  }
  ```

#### Invalid Email Test Cases
- `moneyfex_staff_user_invalid_email` - Invalid email format
- `moneyfex_staff_user_invalid_email_format` - Email without @ symbol
- `moneyfex_staff_user_invalid_email_domain` - Invalid domain format
- `moneyfex_staff_user_special_chars_email` - Email with special characters
- `moneyfex_staff_user_whitespace_email` - Email with whitespace
- `moneyfex_staff_user_case_sensitive_email` - Email in uppercase
- `moneyfex_staff_user_sql_injection_email` - SQL injection attempt
- `moneyfex_staff_user_xss_email` - XSS attempt
- `moneyfex_staff_user_long_email` - Very long email address

#### Invalid Staff Code Test Cases
- `moneyfex_staff_user_invalid_staff_code` - Invalid staff code (00000)
- `moneyfex_staff_user_invalid_staff_code_empty` - Empty staff code
- `moneyfex_staff_user_invalid_staff_code_short` - Short staff code
- `moneyfex_staff_user_whitespace_staff_code` - Staff code with whitespace
- `moneyfex_staff_user_long_staff_code` - Very long staff code

#### Invalid Password Test Cases
- `moneyfex_staff_user_invalid_password` - Wrong password
- `moneyfex_staff_user_invalid_password_empty` - Empty password
- `moneyfex_staff_user_invalid_password_weak` - Weak password
- `moneyfex_staff_user_whitespace_password` - Password with whitespace
- `moneyfex_staff_user_long_password` - Very long password

#### Empty/Missing Fields Test Cases
- `moneyfex_staff_user_empty_fields` - All fields empty
- `moneyfex_staff_user_missing_email` - Missing email
- `moneyfex_staff_user_missing_staff_code` - Missing staff code
- `moneyfex_staff_user_missing_password` - Missing password

### 2. `features/auth.json`

Simplified authentication payloads organized by feature.

- `valid_staff_user` - Valid credentials
- `invalid_email_format` - Invalid email
- `invalid_staff_code` - Invalid staff code
- `invalid_password` - Invalid password
- `empty_fields` - Empty fields

## Usage in Tests

### Using user_payloads.json

```python
# Get valid user
user = self.payload_manager.get("user_payloads", "moneyfex_staff_user")

# Get invalid email test case
invalid_email_user = self.payload_manager.get("user_payloads", "moneyfex_staff_user_invalid_email")

# Get invalid staff code test case
invalid_staff_code_user = self.payload_manager.get("user_payloads", "moneyfex_staff_user_invalid_staff_code")
```

### Using features/auth.json

```python
# Get valid user from auth feature
user = self.payload_manager.get("features/auth", "valid_staff_user")

# Get invalid email from auth feature
invalid_email = self.payload_manager.get("features/auth", "invalid_email_format")
```

## Payload Priority

The payload manager follows this priority order:
1. Environment-specific payloads (`dev/user_payloads.json`)
2. Common payloads (if environment-specific not found)

## Test Case Mapping

| Test Case | Payload Key |
|----------|-------------|
| Successful login | `moneyfex_staff_user` |
| Invalid email | `moneyfex_staff_user_invalid_email` |
| Invalid staff code | `moneyfex_staff_user_invalid_staff_code` |
| Invalid password | `moneyfex_staff_user_invalid_password` |
| Empty fields | `moneyfex_staff_user_empty_fields` |
| Missing email | `moneyfex_staff_user_missing_email` |
| Missing staff code | `moneyfex_staff_user_missing_staff_code` |
| Missing password | `moneyfex_staff_user_missing_password` |

## Adding New Payloads

When adding new payloads:

1. **Follow naming convention**: `moneyfex_staff_user_<scenario>`
2. **Include description**: Add a `description` field explaining the use case
3. **Keep structure consistent**: Always include `email`, `staffCode`, and `password` fields
4. **Update this README**: Document new payloads in the appropriate section

## Notes

- All payloads are environment-specific to the **dev** environment
- Credentials are for testing purposes only
- Never commit real production credentials
- Update payloads when test data requirements change

