import yaml
import pymongo
from icecream import ic
from urllib.parse import quote_plus

class MongoDBConnector:
    def __init__(self, config_file):
        self.config = self._load_config(config_file)

    def _load_config(self, config_file):
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
        return config

    def _connect_to_db(self):
        uri = f"mongodb://{quote_plus(self.config['user'])}:{quote_plus(self.config['password'])}@{self.config['host']}"
        ic(f"Conection to db: {uri}")
        try:
            client = pymongo.MongoClient(uri, port=self.config['port'], serverSelectionTimeoutMS=3000)
            ic(f"Databases: {client.list_database_names()}") # force connection on a request as the

        except pymongo.errors.ServerSelectionTimeoutError as err:
            ic(f"Error connecting to db: {err}")
            return None

        ic(f"Connected to db: {client}")
        return client[self.config['database']]

    def insert_data_into_teams_stats_collection(self, data: dict):
        print(f"Inserting data into {self.config['teams_stats_collection_name']} collection", flush=True)
        self.insert_data_into_collection({"data":data}, self.config["teams_stats_collection_name"])

    def insert_data_into_games_stats_collection(self, data: dict):
        self.insert_data_into_collection({"data":data}, self.config["games_stats_collection_name"])

    def insert_data_into_collection(self, data, collection_name):
        database = self._connect_to_db()
        if database is None:
            raise Exception("Error connecting to MongoDB")

        ic(f"Inserting data into {collection_name} collection")
        if collection_name not in database.list_collection_names():
            database.create_collection(collection_name)
        collection = database[collection_name]
        result = collection.insert_one(data)
        print(f"Data inserted in db: {database} collection {collection_name} with ID {result.inserted_id}")
