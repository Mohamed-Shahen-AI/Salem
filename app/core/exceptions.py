class AIServiceError(Exception):
    def __init__(self, message: str, original_exception: Exception | None = None):
        self.message = message
        self.original_exception = original_exception
        super().__init__(self.message)


class InvalidCommandError(Exception):
    def __init__(self, message: str, original_text: str = ""):
        self.message = message
        self.original_text = original_text
        super().__init__(self.message)


class AuthenticationError(Exception):
    def __init__(self, message: str = "Invalid or missing API key"):
        self.message = message
        super().__init__(self.message)
