import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from main import app
from model.user_model import User
from db.database import Base, get_db

SQLALCHEMY_DATABASE_URL = (
    "postgresql://postgres:1010@localhost:5432/banking_test"
)

engine = create_engine(SQLALCHEMY_DATABASE_URL)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base.metadata.create_all(bind=engine)


@pytest.fixture()
def db():

    connection = engine.connect()

    transaction = connection.begin()

    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()

    transaction.rollback()

    connection.close()

@pytest.fixture()
def client(db):

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()

@pytest.fixture()
def normal_user(client):

    client.post(
        "/api/auth/register",
        json={
            "name": "Yubi",
            "email": "yubi@gmail.com",
            "password": "2003may17#"
        }
    )

    login_response = client.post(
        "/api/auth/login",
        data={
            "username": "yubi@gmail.com",
            "password": "2003may17#"
        }
    )

    return login_response.json()

@pytest.fixture()
def admin_user(client, db):

    client.post(
        "/api/auth/register",
        json={
            "name": "yubi",
            "email": "yubin@gmail.com",
            "password": "2003may17#"
        }
    )

    user = db.query(User).filter(
        User.email == "yubin@gmail.com"
    ).first()

    assert user is not None

    user.role = "admin"

    db.commit()

    login_response = client.post(
        "/api/auth/login",
        data={
            "username": "yubin@gmail.com",
            "password": "2003may17#"
        }
    )

    return login_response.json()