import pandas as pd
from sklearn.preprocessing import StandardScaler

class Preprocessing:
    def __init__(self, logger):
        self.logger = logger
    

    def prepare_training_data(self, dataset):
        records = [val for val in dataset.values() ]
        dataset = pd.DataFrame(records)

        columns_to_remove = [
            "game_date",
            "home_team_name",
            "away_team_name",
            "home_team_team_name",
            "away_team_team_name",
            "home_team_team_tag",
            "away_team_team_tag",
            "home_team_team_id",
            "away_team_team_id"
        ]

        try:
            dataset.drop(columns_to_remove, axis=1, inplace=True)
        except KeyError as e:
            self.logger.error(f"Error: {e}")
            self.logger.error(f"Columns: {list(dataset.columns)}")
            self.logger.error(f"Columns to remove: {columns_to_remove}")

        #self.logger.debug(f"Dataset after preparation: {dataset.info()}")

        return dataset

    def prepare_inference_data(self, home_team, host_team, dataset):

        dataset = [val for val in dataset.values() ]

        # Find the teams in the dataset
        home_team_stats = None
        host_team_stats = None
        for json_dict in dataset:
            if json_dict["team_name"] == home_team:
                home_team_stats = json_dict
            if json_dict["team_name"] == host_team:
                host_team_stats = json_dict
        if home_team_stats is None or host_team_stats is None:
            raise ValueError("Team not found in dataset")

        # Renaming columns
        columns = list(home_team_stats.keys())
        for col in columns:
            home_team_stats["home_team_"+col] = home_team_stats[col]
            del home_team_stats[col]
            host_team_stats["away_team_"+col] = host_team_stats[col]
            del host_team_stats[col]

        records = {}
        for k,v in home_team_stats.items():
            records[k] = v
        for k,v in host_team_stats.items():
            records[k] = v

        # convert the dictionary to a dataframe
        dataset = pd.DataFrame([records])

        columns_to_remove = [
            "home_team_team_id",
            "away_team_team_id",
            "home_team_team_name",
            "away_team_team_name",
            "home_team_team_tag",
            "away_team_team_tag",
        ]

        dataset.drop(columns_to_remove, axis=1, inplace=True)

        # print(f"Infernce data after preparation")
        # print(f"Info: {dataset.info()}")
        # print(f"Records: {dataset}")


        return dataset


    def standardize_train_data(self, dataset):    
        columns = list(dataset.columns)
        target_column = dataset.pop("home_team_won")
        scaler = StandardScaler()
        dataset = scaler.fit_transform(dataset).tolist()
        # merge target column with dataset
        dataset = [[target_column.iloc[i].item()] + list(row) for i, row in enumerate(dataset)]
        return dataset, columns, scaler
            
    def standardize_inference_data(self, dataset, scaler):
        columns = list(dataset.columns)
        dataset = scaler.transform(dataset).tolist()
        return dataset, columns


    def get_teams_statistics(self, home_team, host_team, teams_stats):
        home_team_stats = None
        host_team_stats = None
        for json_dict in teams_stats:
            if json_dict["TEAM_NAME"] == home_team:
                home_team_stats = json_dict
            if json_dict["TEAM_NAME"] == host_team:
                host_team_stats = json_dict

        for key in ["TEAM_NAME", "TEAM_ABBREVIATION", "TEAM_ID"]:
            del home_team_stats[key]
            del host_team_stats[key]

        return home_team_stats, host_team_stats