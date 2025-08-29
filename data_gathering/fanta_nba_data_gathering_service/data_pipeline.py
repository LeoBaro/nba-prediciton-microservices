from icecream import ic

class DataPipeline:

    def __init__(self, mongo_db_connector, nba_data_service, nba_data_preprocessor):
        self.mongo_db_connector = mongo_db_connector
        self.nba_data_service = nba_data_service
        self.nba_data_preprocessor = nba_data_preprocessor
            
    def update_mongo_database_with_latest_data(self):
        
        ic("Downloading data..")
        games_df = self.nba_data_service.get_played_games_of_current_season()

        ic("Preprocessing data..")
        self.nba_data_preprocessor.set_games(games_df)
        games_statistics_dict, teams_statistics_dict = self.nba_data_preprocessor.get_stats()

        ic("Sending data to MongoDB..")
        self.mongo_db_connector.insert_data_into_games_stats_collection(games_statistics_dict)
        self.mongo_db_connector.insert_data_into_teams_stats_collection(teams_statistics_dict)
