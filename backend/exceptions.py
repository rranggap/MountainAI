class MountainAIException(Exception):
    """Base exception for MountainAI"""
    pass

class AIError(MountainAIException):
    """Error related to AI service"""
    pass

class DatabaseError(MountainAIException):
    """Error related to database operations"""
    pass

class ValidationError(MountainAIException):
    """Error related to input validation"""
    pass