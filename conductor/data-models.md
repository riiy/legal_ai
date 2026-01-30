# Data Models

## Core Entities

### User (`users`)
- `id`: UUID (Primary Key)
- `email`: String (Unique)
- `name`: String
- `hashed_password`: String
- `is_email_verified`: Boolean
- `email_verification_code`: String (Optional)
- `email_verification_expires_at`: DateTime
- `last_verification_sent_at`: DateTime

### Lawyer (`lawyers`)
- `id`: UUID (Primary Key)
- `email`: String (Unique)
- `name`: String
- `law_firm`: String
- `license_number`: String
- `specialties`: JSON (List of strings)
- `phone`: String
- `verified`: Boolean (Platform verification)
- `is_email_verified`: Boolean
- `rating`: Float
- `review_count`: Integer
- `case_count`: Integer
- `experience`: Integer (Years)
- `win_rate`: Float
- `location`: String
- `introduction`: String
- `tags`: JSON

### Case (`cases`)
- `id`: UUID (Primary Key)
- `user_id`: ForeignKey(users.id)
- `conversation`: JSON (List of chat messages)
- `evidence`: JSON (List of file references)
- `analysis`: JSON (AI report data)
- `status`: String (`draft`, `analyzed`, `completed`)
- `total_tokens_used`: Integer
- `total_points_cost`: Integer

### Admin (`admins`)
- `id`: UUID (Primary Key)
- `email`: String (Unique)
- `name`: String
- `hashed_password`: String

## Points System

### User/Lawyer Point Account
- `balance`: Integer
- `total_earned`: Integer
- `total_spent`: Integer

### Point Transaction (`point_transactions`)
- `account_type`: `user` | `lawyer`
- `account_id`: UUID
- `amount`: Integer
- `balance_after`: Integer
- `transaction_type`: `register`, `invite`, `checkin`, `case_chat`, `case_view`, `recharge`
- `reference_id`: UUID (Optional)
- `description`: String

### Invitation System
- `InvitationCode`: Stores codes and their owners.
- `InvitationUsage`: Tracks when and by whom a code was used.

### Engagement
- `DailyCheckin`: Tracks daily login rewards.
- `CasePointUsage`: Tracks token consumption for specific cases.
- `LawyerCaseAccess`: Tracks which lawyers have unlocked which case details or contact info.

## Infrastructure

### Email Log (`email_logs`)
- Tracks sent emails, status, and retry attempts.

### IP Rate Limit (`ip_rate_limits`)
- Tracks request counts per IP to prevent abuse.
