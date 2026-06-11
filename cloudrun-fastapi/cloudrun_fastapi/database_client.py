from sqlalchemy import create_engine

class DatabaseClient:
    def __init__(self) -> None:
        self.database = "postgresql://postgres:password@postgres:5432/fakedata"
        self.engine = create_engine(
            self.database
            )