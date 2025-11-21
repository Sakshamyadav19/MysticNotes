"""Configuration management for StudyBuddy backend."""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration."""
    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    
    # Sanity
    SANITY_PROJECT_ID = os.getenv("SANITY_PROJECT_ID", "m8qel8d9")
    SANITY_DATASET = os.getenv("SANITY_DATASET", "production")
    SANITY_API_TOKEN = os.getenv("SANITY_API_TOKEN", "")
    SANITY_API_VERSION = "2024-01-01"
    
    # OpenRouter
    OPENROUTER_API_KEY = os.getenv(
        "OPENROUTER_API_KEY",
        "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"
    )
    OPENROUTER_BASE_URL = os.getenv(
        "OPENROUTER_BASE_URL",
        "https://openrouter.ai/api/v1"
    )
    OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")
    OPENROUTER_EMBEDDING_MODEL = os.getenv(
        "OPENROUTER_EMBEDDING_MODEL",
        "text-embedding-3-large"
    )
    
    # RedisVL
    REDISVL_HOST = os.getenv("REDISVL_HOST", "localhost")
    REDISVL_PORT = int(os.getenv("REDISVL_PORT", "6379"))
    REDISVL_PASSWORD = os.getenv("REDISVL_PASSWORD", "")
    REDISVL_INDEX_NAME = os.getenv("REDISVL_INDEX_NAME", "studybuddy_vectors")
    
    # Lightpanda
    LIGHTPANDA_HOST = os.getenv("LIGHTPANDA_HOST", "127.0.0.1")
    LIGHTPANDA_PORT = int(os.getenv("LIGHTPANDA_PORT", "9222"))
    LIGHTPANDA_PATH = os.getenv("LIGHTPANDA_PATH", "node_modules/@lightpanda/browser")
    
    # TTS
    TTS_API_URL = os.getenv("TTS_API_URL", "")
    TTS_API_KEY = os.getenv("TTS_API_KEY", "")

    # Notion MCP
    NOTION_MCP_URL = os.getenv("NOTION_MCP_URL", "https://mcp.mcptotal.io/mcp-oq5tmk4guilbsyv7izg6")
    NOTION_MCP_KEY = os.getenv("NOTION_MCP_KEY", "OR23FOPYabrRA4kUeXz7")
    REDIS_MEMORY_URL = os.getenv("REDIS_MEMORY_URL", "http://localhost:8001")
    
    # CORS
    CORS_ORIGINS = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://localhost:3001"
    ).split(",")
    
    # Processing
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    CHUNK_SIZE = 1000  # Characters per chunk for RAG
    TOP_K_CHUNKS = 5  # Number of chunks to retrieve for RAG


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}

