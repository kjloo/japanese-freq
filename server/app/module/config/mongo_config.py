import os


class MongoConfig:
    def __init__(self, config: dict[str]):
        """
        Initialize the MongoConfig class.
        :param config: A dictionary containing the configuration.
        """

        # Load configuration from the YAML file
        mongo = config.get("mongo", {})
        self.host = os.getenv("MONGO_HOST", mongo.get("host"))
        self.port = (
            int(os.environ["MONGO_PORT"])
            if "MONGO_PORT" in os.environ
            else mongo.get("port")
        )
        self.db = mongo.get("db")
        self.user = os.getenv("MONGO_USER", mongo.get("user"))
        self.password = os.getenv("MONGO_PASSWORD", mongo.get("password"))

    def get_server_url(self) -> str:
        """
        Get the server URL in the format "host:port".
        :return: The server URL.
        """
        return f"mongodb://{self.user}:{self.password}@{self.host}:{self.port}/{self.db}?authSource=admin"
