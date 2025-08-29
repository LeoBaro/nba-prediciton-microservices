from datetime import datetime, timedelta

def get_win_percentage(team_games):
    if len(team_games) == 0:
        return 0  # Return 0 if no games were played in the last month

    wins = team_games[team_games['WL'] == 'W'].shape[0]
    total_games = team_games.shape[0]
    
    return wins / total_games


def get_avg_points(team_games):
    if len(team_games) == 0:
        return 0  # Return 0 if no games were played in the last month

    avg_points = team_games['PTS'].mean()
    
    return avg_points.item()

def get_avg_points_allowed(team_games, all_games):
    if len(team_games) == 0:
        return 0

    avg_points_allowed = team_games.apply(
        lambda row: all_games[(all_games['GAME_ID'] == row['GAME_ID']) & (all_games['TEAM_ID'] != row['TEAM_ID'])]['PTS'].values[0], axis=1
    ).mean()
    
    return avg_points_allowed.item()

def get_avg_rebounds(team_games):    
    if len(team_games) == 0:
        return 0

    avg_rebounds = team_games['REB'].mean()
    
    return avg_rebounds.item()

def get_team_form_weighted(team_games):
    total_games = len(team_games)
    if total_games == 0:
        return 0
    # Consider only the last 5 games if there are at least 5 games played
    recent_games = team_games['WL'].iloc[-5:] if total_games >= 5 else team_games['WL']

    # Calculate the weighted score: 1 point for each win, scaled by the number of games considered
    form_score = recent_games.apply(lambda x: 1 if x == 'W' else 0).sum()

    # Scale the form score to a value between 0 and 1
    scaled_score = form_score / 5

    # If fewer than 5 games are played, scale proportionally
    if total_games < 5:
        scaled_score *= total_games / 5

    return scaled_score
