import re
import os

from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

from ai_companion.settings import settings


def get_chat_model(temperature: float = 0.7, provider: str = None, model_name: str = None):
    """
    Get a chat model based on the specified provider or default from settings.
    
    Args:
        temperature: Model temperature (default: 0.7)
        provider: Model provider ("groq", "openai", or None for default from settings)
        model_name: Specific model name to use (overrides settings)
    
    Returns:
        Chat model instance
    """
    if provider is None:
        provider = settings.CHAT_MODEL_PROVIDER
    
    if provider.lower() == "openai":
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required for OpenAI models")
        
        # Use provided model_name or fall back to settings
        model_to_use = model_name if model_name else settings.OPENAI_MODEL_NAME
        
        return ChatOpenAI(
            api_key=settings.OPENAI_API_KEY,
            model=model_to_use,
            temperature=temperature,
        )
    elif provider.lower() == "groq":
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is required for Groq models")
        
        # Use provided model_name or fall back to settings
        model_to_use = model_name if model_name else settings.TEXT_MODEL_NAME
        
        return ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model_name=model_to_use,
            temperature=temperature,
        )
    else:
        raise ValueError(f"Unsupported model provider: {provider}")


def get_groq_model(temperature: float = 0.7):
    """Get a Groq chat model (legacy function for backward compatibility)"""
    return get_chat_model(temperature=temperature, provider="groq")


def get_openai_model(temperature: float = 0.7):
    """Get an OpenAI chat model"""
    return get_chat_model(temperature=temperature, provider="openai")


def get_text_to_speech_module():
    # Lazy import to avoid optional dependency at import time
    try:
        from ai_companion.modules.speech import TextToSpeech  # type: ignore
    except Exception as e:
        raise ImportError("Text-to-Speech module not available. Install elevenlabs or remove audio features.") from e
    return TextToSpeech()


def get_text_to_image_module():
    # Lazy import to avoid optional dependency at import time
    try:
        from ai_companion.modules.image.text_to_image import TextToImage  # type: ignore
    except Exception as e:
        raise ImportError("Text-to-Image module not available. Remove image features if not needed.") from e
    return TextToImage()


def get_image_to_text_module():
    # Lazy import to avoid optional dependency at import time
    try:
        from ai_companion.modules.image.image_to_text import ImageToText  # type: ignore
    except Exception as e:
        raise ImportError("Image-to-Text module not available. Remove image features if not needed.") from e
    return ImageToText()


def remove_asterisk_content(text: str) -> str:
    """Remove content between asterisks from the text."""
    return re.sub(r"\*.*?\*", "", text).strip()


class AsteriskRemovalParser(StrOutputParser):
    def parse(self, text):
        return remove_asterisk_content(super().parse(text))
