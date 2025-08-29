import json
import pandas as pd
from icecream import ic
from datetime import datetime
from fanta_nba_data_gathering_service.data_preprocessors.statistics import (
    get_avg_points, 
    get_avg_points_allowed, 
    get_avg_rebounds, 
    get_team_form_weighted, 
    get_win_percentage
)
import numpy as np
from tqdm import tqdm

class NbaApiDataPreProcessor:
    def __init__(self, season_id):
        self.s_games = []
        self.name_to_id = {}
        self.tag_to_id = {}
        self.name_to_tag = {}
        self.season_id = season_id
        #self.first_game_date = None

    def set_games(self, games: pd.DataFrame):
        self.s_games = games[games["SEASON_ID"] == self.season_id]

        team_tags = list(dict.fromkeys(self.s_games["TEAM_ABBREVIATION"]))
        team_ids = list(dict.fromkeys(self.s_games["TEAM_ID"]))
        team_names = list(dict.fromkeys(self.s_games["TEAM_NAME"]))
        self.name_to_id = dict(zip(team_names, team_ids))
        self.tag_to_id = dict(zip(team_tags, team_ids))
        self.id_to_name = dict(zip(team_ids, team_names))
        ic(f"Found {len(self.s_games)} games and {len(team_ids)} teams")

        self.s_games.loc[:, 'GAME_DATE'] = pd.to_datetime(self.s_games['GAME_DATE'])
        #self.first_game_date = self.s_games["GAME_DATE"].min()

        self.name_to_tag = dict(zip(team_names, team_tags))
        for n, i in self.name_to_id.items():
            ic(i, n, self.name_to_tag[n])
        
        print(list(self.name_to_id.keys()))


    def get_stats(self):
        """
        "1612709924": {
            'team_id': 1612709924, 
            'team_name': 'Ontario Clippers', 
            'team_tag': 'ONT', 
            'home_games': 17, 
            'away_games': 17, 
            'total_games': 34, 
            'win_percentage': 0.4411764705882353, 
            'avg_points': 112.11764705882354, 
            'avg_rebounds': 43.35294117647059, 
            'team_form_weighted': 15
        }
        "0022300088": {
            'game_date': Timestamp('2023-10-28 00:00:00'), 
            'home_team_name': 'Chicago Bulls', 
            'away_team_name': 'Detroit Pistons', 
            'home_team_won': 0, 
            'home_team_team_id': 1610612741, 
            'home_team_team_name': 'Chicago Bulls', 
            'home_team_team_tag': 'CHI', 
            'home_team_home_games': 2, 
            'home_team_away_games': 0, 
            'home_team_total_games': 2, 
            'home_team_win_percentage': 0.5, 
            'home_team_avg_points': 104.0, 
            'home_team_avg_rebounds': 47.0, 
            'home_team_team_form_weighted': 1, 
            'away_team_team_id': 1610612765, 
            'away_team_team_name': 'Detroit Pistons', 
            'away_team_team_tag': 'DET', 
            'away_team_home_games': 0, 
            'away_team_away_games': 2, 
            'away_team_total_games': 2, 
            'away_team_win_percentage': 0.5, 
            'away_team_avg_points': 106.5, 
            'away_team_avg_rebounds': 54.5, 
            'away_team_team_form_weighted': 1
        }
        """
        today_teams_stats = self.get_today_teams_stats()
        games_stats = self.get_games_stats()
        self.remove_numpy_types(games_stats)
        self.remove_numpy_types(today_teams_stats)
        return games_stats, today_teams_stats

    def remove_numpy_types(self, stats):
        for k, v in stats.items():
            for key, val in v.items():
                if isinstance(val, np.ndarray):
                    stats[k][key] = val.item()
        return stats
    

    def get_games_stats(self):
        # Builds a dictionary containing an entry for each game in the season
        # The entry contains the stats (at that point in time) of the two teams playing the game
        games_stats = {}
        ic("Building games stats..")
        for index, game in tqdm(self.s_games.iterrows()):
            home_team_id = game['TEAM_ID']
            game_id = game['GAME_ID']
            game_date = game['GAME_DATE']
            games_until_date = self.s_games[self.s_games['GAME_DATE'] < game_date]
            home_team_stats = self.get_team_stats_from_games(games_until_date, home_team_id)
            
            away_team_id = self.get_opponent_team_id_from_matchup_str(game["MATCHUP"])
            away_team_stats = self.get_team_stats_from_games(games_until_date, away_team_id)

            if home_team_stats["total_games"] <= 1 or away_team_stats["total_games"] <= 1:
                continue

            games_stats[game_id] = {
                'home_team_stats': home_team_stats,
                'away_team_stats': away_team_stats,
                'game_date': str(game_date),
                'home_team_name': self.id_to_name[home_team_id],
                'away_team_name': self.id_to_name[away_team_id],
                'home_team_won': 1 if game['WL'] == 'W' else 0
            }

        games_stats = self.normalize_games_stats(games_stats)
        
        return games_stats


    def normalize_games_stats(self, games_stats):
        for game_id, gs in games_stats.items():
            for key, val in gs['home_team_stats'].items():
                gs[f"home_team_{key}"] = val
            for key, val in gs['away_team_stats'].items():
                gs[f"away_team_{key}"] = val
            del gs['home_team_stats']
            del gs['away_team_stats']

        return games_stats

    def get_opponent_team_id_from_matchup_str(self, matchup_str):
        loc = "vs."
        if loc in matchup_str:
            return self.tag_to_id[matchup_str.split(loc)[1].strip()]
        loc = "@"
        if loc in matchup_str:
            return self.tag_to_id[matchup_str.split(loc)[1].strip()]

    def get_team_id(self, team_name: str, team_tag: str) -> int:
        if team_name is not None:
            return self.name_to_id[team_name]
        if team_tag is not None:
            return self.tag_to_id[team_tag]

    # def filter_games(self, games, end_date: datetime = None):
    #     if end_date is not None:
    #         games = games[(games['GAME_DATE'] >=  self.first_game_date) & (games['GAME_DATE'] < end_date)]


    def get_today_teams_stats(self):
        teams_stats = {}
        for _, team_id in self.name_to_id.items():
            teams_stats[str(team_id)] = self.get_team_stats_from_games(self.s_games, team_id)
        return teams_stats


    def get_team_stats_from_games(self, games, team_id):
        
        t_home_games, t_away_games, all_games = self.get_team_games(games, team_id=team_id)
        team_name = self.id_to_name[team_id]
        
        return {
            'team_id'             : team_id,
            'team_name'           : team_name,
            'team_tag'            : self.name_to_tag[team_name],
            'home_games'          : len(t_home_games),
            'away_games'          : len(t_away_games),
            'total_games'         : len(all_games),
            'win_percentage'      : get_win_percentage(all_games),
            'avg_points'          : get_avg_points(all_games),
            # 'avg_points_allowed_last_month'  : get_avg_points_allowed(all_games, self.s_games),
            'avg_rebounds'        : get_avg_rebounds(all_games),
            'team_form_weighted'  : get_team_form_weighted(all_games)
        }



    def get_team_games(self, games, team_id = None, team_name = None, team_tag = None):

        if not team_id and not team_name and not team_tag:
            raise ValueError(f"team_id, team_name and team_tag are None")
        if not team_id:
            team_id = self.get_team_id(team_name, team_tag)      

        loc = "vs."
        t_home_games = games[(games['TEAM_ID'] == team_id) & games['MATCHUP'].str.contains(loc)]

        loc = "@"
        t_away_games = games[(games['TEAM_ID'] == team_id) & games['MATCHUP'].str.contains(loc)] 

        all_games = games[(games['TEAM_ID'] == team_id)]
        
        return t_home_games, t_away_games, all_games
