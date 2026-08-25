"""Exceptions the service layer raises so the views can decide what to show."""


class AppError(Exception):
    """Base error. Everything below is caught by the blueprints."""

    status_code = 400

    def __init__(self, message):
        super().__init__(message)
        self.message = message


class ValidationError(AppError):
    status_code = 400

    def __init__(self, message, field=None):
        super().__init__(message)
        self.field = field


class NotFoundError(AppError):
    status_code = 404


class DuplicateError(AppError):
    status_code = 409


class InsufficientStockError(AppError):
    status_code = 400
