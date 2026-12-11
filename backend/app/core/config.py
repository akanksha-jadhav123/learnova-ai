from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Learnova AI"
    API_V1_STR: str = "/api/v1"
    
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8001
    COLLECTION_NAME: str = "study_materials"
    
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    GEMINI_API_KEY: str = "AIzaSy..." # Yahan apni key daalein

    class Config:
        env_file = ".env" # Yeh line zaroori hai

settings = Settings()