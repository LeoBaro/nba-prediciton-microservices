import logging
import json
import pathlib
from fanta_nba_data_preprocessing_service.preprocessing import Preprocessing
from sklearn.preprocessing import StandardScaler

current_dir = pathlib.Path(__file__).parent.absolute()

def test_preprocessing():
    
    p = Preprocessing(
        logging.getLogger("test_preprocessing")
    )

    with open(current_dir / 'teams_stats.json') as f:
        teams_stats = json.load(f)
    
    with open(current_dir / 'games_stats.json') as f:
        games_stats = json.load(f)
        
    data, columns, scaler = p.standardize_train_data(
        p.prepare_training_data(
            games_stats
        )
    )
    # print(data)

    data = p.standardize_inference_data(
        p.prepare_inference_data(
            "Ontario Clippers", "Chicago Bulls", teams_stats
        ), scaler
    )
    print(data)
