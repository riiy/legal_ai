"""
Standardized message constants for consistent user-facing messages.
"""

# Auth messages
EMAIL_ALREADY_EXISTS = "该邮箱已被注册"
INVALID_CREDENTIALS = "邮箱或密码错误"
EMAIL_NOT_VERIFIED = "请先验证邮箱"
EMAIL_ALREADY_VERIFIED = "邮箱已验证"
VERIFICATION_SUCCESS = "验证成功"
VERIFICATION_CODE_SENT = "验证码已发送"
INVALID_ROLE = "无效的角色"
ACCOUNT_NOT_FOUND = "未找到该账号"

# Verification messages
VERIFICATION_CODE_INVALID = "验证码错误"
VERIFICATION_CODE_EXPIRED = "验证码已过期"
RATE_LIMIT_EXCEEDED = "请求过于频繁，请在60秒后再试"
RATE_LIMIT_DAILY = "今日请求次数已达上限"

# CAPTCHA messages
CAPTCHA_FAILED = "人机验证失败"

# Case messages
CASE_NOT_FOUND = "案件不存在"
INSUFFICIENT_POINTS_CASE = "积分不足，无法创建案件。请通过邀请好友或每日打卡获取积分。"
CASE_DELETED = "案件已被删除"

# Points messages
INSUFFICIENT_POINTS = "积分不足"
POINTS_ADDED = "积分已添加"
POINTS_DEDUCTED = "积分已扣除"

# Invitation messages
INVALID_INVITATION_CODE = "邀请码无效"
INVITATION_CODE_USED = "邀请码已使用"

# Lawyer messages
LAWYER_NOT_FOUND = "律师不存在"
LAWYER_NOT_VERIFIED = "律师未通过验证"

# Admin messages
UNAUTHORIZED = "无权限访问"
