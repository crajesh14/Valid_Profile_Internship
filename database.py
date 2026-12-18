import os
from dotenv import load_dotenv
from sqlalchemy import Column, Integer, String, MetaData, Table, URL, create_engine

load_dotenv()
mode = os.environ["DB_TYPE"]
if mode == "mysql":
    url = URL.create("mysql+mysqlconnector", username=os.environ["DB_USER"],
                     password=os.environ["DB_PASSWORD"], host=os.environ["DB_HOST"],
                     database="jwt")
elif mode == "sqlite":
    url = "sqlite:///jwt_practice.db"
else:
    raise ValueError("Choose mysql or sqlite")

engine = create_engine(url, pool_pre_ping=True)
metadata = MetaData()
users = Table("users", metadata,
    Column("id", Integer, primary_key=True),
    Column("first_name", String(50), nullable=False),
    Column("last_name", String(50), nullable=False),
    Column("email", String(254), unique=True, nullable=False),
    Column("phone_number", String(15), nullable=False),
    Column("password", String(255), nullable=False),
    Column("role", String(20), default="user", nullable=False),
    Column("status", String(20), default="active", nullable=False), sqlite_autoincrement=True)
metadata.create_all(engine)
