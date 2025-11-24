from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OUTLOOK_EMAIL: str
    TENANT_ID: str
    CLIENT_ID: str
    CLIENT_SECRET: str

    COMPANY_NAME: str
    COMPANY_ADDRESS: str
    COMPANY_GST: str
    COMPANY_PHONE: str
    COMPANY_EMAIL: str
    CURRENCY: str = "Rs."
    LOGO_PATH: str = ""

    INVOICE_DIR: str = "invoices"
    EXCEL_FILE: str = "invoices.xlsx"

    HOST: str = "0.0.0.0"
    PORT: int = 8000

    class Config:
        env_file = ".env"

settings = Settings()
