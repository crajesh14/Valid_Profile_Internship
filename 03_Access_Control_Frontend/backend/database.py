import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import (
    create_engine,
    MetaData,
    Table,
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    URL,
    func
)

# Load environment variables
load_dotenv(Path(__file__).with_name(".env"))

# Database connection
database_url = URL.create(
    drivername="mysql+mysqlconnector",
    username=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host=os.environ["DB_HOST"],
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.environ["DB_NAME"]
)

engine = create_engine(
    database_url,
    pool_pre_ping=True
)

metadata = MetaData()


# 1. Roles Table
roles = Table(
    "roles",
    metadata,

    Column("id", Integer, primary_key=True,
           autoincrement=True),

    Column("name", String(50),
           unique=True, nullable=False),

    Column("description", String(255)),

    Column("created_at", DateTime,
           server_default=func.now(), nullable=False)
)


# 2. Permissions Table
permissions = Table(
    "permissions",
    metadata,

    Column("id", Integer, primary_key=True,
           autoincrement=True),

    Column("name", String(100),
           unique=True, nullable=False),

    Column("description", String(255))
)


# 3. Role Permissions Table
role_permissions = Table(
    "role_permissions",
    metadata,

    Column(
        "role_id",
        Integer,
        ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True
    ),

    Column(
        "permission_id",
        Integer,
        ForeignKey("permissions.id", ondelete="CASCADE"),
        primary_key=True
    )
)


# 4. Users Table
users = Table(
    "users",
    metadata,

    Column("id", Integer, primary_key=True,
           autoincrement=True),

    Column("first_name", String(50), nullable=False),

    Column("last_name", String(50), nullable=False),

    Column("email", String(255),
           unique=True, nullable=False),

    Column("phone_number", String(15), nullable=False),

    Column("password", String(255), nullable=False),

    Column(
        "role_id",
        Integer,
        ForeignKey("roles.id", ondelete="RESTRICT"),
        nullable=False
    ),

    Column("status", String(20),
           server_default="active", nullable=False),

    Column("created_at", DateTime,
           server_default=func.now(), nullable=False),

    Column("updated_at", DateTime,
           server_default=func.now(),
           onupdate=func.now(), nullable=False)
)


# 5. Refresh Tokens Table
refresh_tokens = Table(
    "refresh_tokens",
    metadata,

    Column("id", Integer, primary_key=True,
           autoincrement=True),

    Column(
        "user_id",
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    ),

    Column("token_hash", String(64),
           unique=True, nullable=False),

    Column("expires_at", DateTime, nullable=False),

    Column("created_at", DateTime,
           server_default=func.now(), nullable=False)
)


# Create all tables
def create_tables():
    metadata.create_all(engine)
    print("All database tables created successfully")


if __name__ == "__main__":
    create_tables()