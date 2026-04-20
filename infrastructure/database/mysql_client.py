from dataclasses import dataclass

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine


@dataclass
class DatabaseConfig:
    host: str
    port: int
    username: str
    password: str
    db_name: str


def init_engine(config: DatabaseConfig) -> Engine:
    connection_url = (
        f"mysql+pymysql://{config.username}:{config.password}"
        f"@{config.host}:{config.port}/{config.db_name}"
    )
    return create_engine(connection_url, pool_pre_ping=True, future=True)
