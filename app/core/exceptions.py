from fastapi import HTTPException, status

class SessionNotFoundError(HTTPException):
    """Raised when a session is not found."""
    def __init__(self, detail: str = "Session not found"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)

class MessageValidationError(HTTPException):
    """Raised when message validation fails."""
    def __init__(self, detail: str = "Invalid message data"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

class UnauthorizedError(HTTPException):
    """Raised when user is not authorized."""
    def __init__(self, detail: str = "Unauthorized"):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)
