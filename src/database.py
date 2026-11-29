"""Conexões MySQL usadas pelos repositórios da aplicação."""

import os
from contextlib import contextmanager


class MySQLDatabase:
    def __init__(self, host, port, user, password, database):
        self.config = {
            "host": host,
            "port": port,
            "user": user,
            "password": password,
            "database": database,
        }

    @classmethod
    def from_environment(cls):
        return cls(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "controle_visitantes"),
        )

    @contextmanager
    def connection(self):
        try:
            import mysql.connector
        except ImportError as erro:
            raise RuntimeError(
                "Dependência MySQL ausente. Instale requirements.txt."
            ) from erro

        conexao = mysql.connector.connect(**self.config)
        try:
            yield conexao
            conexao.commit()
        except Exception:
            conexao.rollback()
            raise
        finally:
            conexao.close()
