from mongoengine import connect

from app.module.config.mongo_config import MongoConfig
from app.module.config_module import config


def initialize_mongo_connection():
    """
    Initialize the MongoDB connection using the provided configuration.
    """
    if config.TESTING:
        return

    mongo_config = config.MONGO_CONFIG
    if not isinstance(mongo_config, MongoConfig):
        raise TypeError(f"Expected MongoConfig instance, got: {type(mongo_config)}")
    connect(
        db=mongo_config.db,
        host=mongo_config.host,
        port=mongo_config.port,
        username=mongo_config.user,
        password=mongo_config.password,
        authentication_source="admin",
    )
