"""MongoDB test container shared by integration tests (requires Docker)."""

import pytest
from mongoengine import connect, disconnect
from testcontainers.mongodb import MongoDbContainer


@pytest.fixture(scope="session")
def mongo_test():
    with MongoDbContainer("mongo:8.0.8") as mongo:
        disconnect(alias="default")
        connect(
            host=mongo.get_connection_url(),
            alias="default",
            uuidRepresentation="standard",
        )
        yield
        disconnect(alias="default")
