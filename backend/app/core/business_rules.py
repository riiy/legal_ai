"""
Business rules and constants for the points economy and other features.
"""

# Points economy rules
USER_REGISTRATION_POINTS = 100
LAWYER_REGISTRATION_POINTS = 1000
DAILY_CHECKIN_POINTS = 10
REFERRER_BONUS_POINTS = 50
INVITEE_BONUS_POINTS = 200

# Token to points conversion
TOKENS_PER_POINT = 1000

# Rate limits
VERIFICATION_CODE_COOLDOWN_SECONDS = 60
VERIFICATION_CODE_EXPIRY_MINUTES = 10
IP_RATE_LIMIT_DAILY = 10

# Case points
CASE_UNLOCK_COST_PERCENTAGE = 0.5  # Lawyer pays 50% of case points to unlock
