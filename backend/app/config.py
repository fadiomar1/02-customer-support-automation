from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings,SettingsConfigDict
BASE_DIR=Path(__file__).resolve().parent.parent
DATA_DIR=BASE_DIR/"data"
DATA_DIR.mkdir(exist_ok=True)
class Settings(BaseSettings):
    app_name:str="SupportFlow AI"
    app_version:str="1.0.0"
    database_url:str=f"sqlite:///{(DATA_DIR/'supportflow.db').as_posix()}"
    supportflow_token:str=""
    ollama_base_url:str="http://127.0.0.1:11434"
    ollama_model:str="qwen3.5:4b"
    llm_timeout:int=Field(default=90,ge=5,le=120)
    max_retries:int=Field(default=2,ge=1,le=2)
    sandbox_mode:bool=True
    model_config=SettingsConfigDict(env_file=BASE_DIR/".env",extra="ignore")
settings=Settings()
