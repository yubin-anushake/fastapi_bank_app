class AppException(Exception):

    def __init__(self, message: str, status_code: int, error_type: str):

        self.message = message
        self.status_code = status_code
        self.error_type = error_type
        super().__init__(message)


class NotFoundException(AppException):

    def __init__(self, message="Account not found"):

        super().__init__(message, 404, "not_found")


class BadRequestException(AppException):

    def __init__(self, message="Bad request"):

        super().__init__(message, 400, "bad_request")

class UnauthorizedException(AppException):

    def __init__(self, message="Invalid credentials"):

        super().__init__(message, 401, "invalid_credentials")


class ForbiddenException(AppException):

    def __init__(self, message="Forbidden"):

        super().__init__(message, 403, "forbidden")

class InternalServerException(AppException):

    def __init__(self, message="Internal server error"):

        super().__init__(message, 500, "internal_server_error")