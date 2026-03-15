from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Detection Engineering Hub"
    DATABASE_URL: str = "sqlite:///./poc.db"
    # TODO: Replace with real Jira credentials
    JIRA_BASE_URL: str = "https://your-org.atlassian.net"
    JIRA_API_TOKEN: str = ""
    JIRA_USER_EMAIL: str = ""
    JIRA_PROJECT_KEY: str = "DET"
    # TODO: Replace with real git repo verification endpoint if needed
    GIT_VERIFY_ENABLED: bool = False
    UPLOAD_DIR: str = "uploads"
    CONFLUENCE_BASE_URL: str = ""
    CONFLUENCE_API_TOKEN: str = ""
    CONFLUENCE_USER_EMAIL: str = ""
    VIRUSTOTAL_API_KEY: str = ""
    # Auth
    JWT_SECRET_KEY: str = "change-me-in-production-use-a-real-secret"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 480  # 8 hours

    class Config:
        env_file = ".env"


settings = Settings()
