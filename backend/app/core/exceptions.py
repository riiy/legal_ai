"""
Custom exception hierarchy for the application.
"""


class AppException(Exception):
    """Base exception for application errors."""

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class ResourceNotFoundError(AppException):
    """Raised when a requested resource does not exist."""

    def __init__(self, resource: str = "资源"):
        super().__init__(f"{resource}不存在", status_code=404)


class InsufficientPointsError(AppException):
    """Raised when user/lawyer has insufficient points."""

    def __init__(self, message: str = "积分不足"):
        super().__init__(message, status_code=402)


class EmailAlreadyExistsError(AppException):
    """Raised when attempting to register with an existing email."""

    def __init__(self):
        super().__init__("该邮箱已被注册", status_code=400)


class InvalidCredentialsError(AppException):
    """Raised when login credentials are invalid."""

    def __init__(self):
        super().__init__("邮箱或密码错误", status_code=401)


class EmailNotVerifiedError(AppException):
    """Raised when email verification is required but not completed."""

    def __init__(self):
        super().__init__("请先验证邮箱", status_code=403)


class InvalidInvitationCodeError(AppException):
    """Raised when invitation code is invalid or expired."""

    def __init__(self):
        super().__init__("邀请码无效", status_code=400)


class VerificationCodeExpiredError(AppException):
    """Raised when verification code has expired."""

    def __init__(self):
        super().__init__("验证码已过期", status_code=400)


class VerificationCodeInvalidError(AppException):
    """Raised when verification code is incorrect."""

    def __init__(self):
        super().__init__("验证码错误", status_code=400)


class RateLimitExceededError(AppException):
    """Raised when rate limit is exceeded."""

    def __init__(self, message: str = "请求过于频繁"):
        super().__init__(message, status_code=429)


class CaptchaValidationError(AppException):
    """Raised when CAPTCHA validation fails."""

    def __init__(self):
        super().__init__("人机验证失败", status_code=400)


class InvalidRoleError(AppException):
    """Raised when an invalid role is specified."""

    def __init__(self):
        super().__init__("无效的角色", status_code=400)
