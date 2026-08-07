from .application import create_app
from .handlers import CommandHandlers, CallbackHandlers

def get_handlers():
    return CommandHandlers(), CallbackHandlers()

__all__ = ["create_app", "get_handlers"]
