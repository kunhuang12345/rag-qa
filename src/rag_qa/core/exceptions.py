class AppError(Exception):
    """可返回给 API 调用方的业务异常。"""

    def __init__(self, code: str, message: str, *, status_code: int = 400) -> None:
        super().__init__(message)
        self.code: str = code
        self.message: str = message
        self.status_code: int = status_code
