import pandas as pd

# Task 1
def loadHikaru(filename):
    '''Load the Hikaru CSV and return only rated games.The source file is not changed. Blank lines       are skipped by pandas.'''
    hikaru = pd.read_csv(filename)
    hikaru = hikaru[hikaru['rated'] == 1].copy()
    return hikaru


# Task 2
def combineGames(hikaru, folder):
    '''Combine filtered Hikaru games with the other three rated datasets.folder contains the CSV        files. Return a new table with common columns.Do not remove duplicates or change the original       Hikaru table.'''
    hikaru = hikaru.copy()
    danya = pd.read_csv(folder + '/danya.csv')
    magnus = pd.read_csv(folder + '/magnus.csv')
    nihal = pd.read_csv(folder + '/nihal.csv')

    danya = danya[danya['rated'] == 1].copy()
    magnus = magnus[magnus['rated'] == 1].copy()
    nihal = nihal[nihal['rated'] == 1].copy()

    hikaru = hikaru.rename({
        'GameID': 'game_id', 'GameNumber': 'game_number',
        'Date': 'date', 'Colour': 'colour', 'Result': 'outcome',
        'OwnRating': 'player_rating', 'OpponentRating': 'opponent_rating'
    }, axis='columns')

    danya = danya.rename({
        'id': 'game_id', 'sequence': 'game_number',
        'played_on': 'date', 'side': 'colour',
        'rating': 'player_rating', 'opponent_elo': 'opponent_rating'
    }, axis='columns')

    magnus = magnus.rename({
        'id': 'game_id', 'sequence': 'game_number',
        'played_on': 'date', 'side': 'colour',
        'rating': 'player_rating', 'opponent_elo': 'opponent_rating'
    }, axis='columns')

    nihal = nihal.rename({
        'game_no': 'game_number', 'result': 'outcome'
    }, axis='columns')

    hikaru['player'] = 'hikaru'
    danya['player'] = 'danya'
    magnus['player'] = 'magnus'
    nihal['player'] = 'nihal'

    columns = ['player', 'game_id', 'game_number', 'date',
               'player_rating', 'opponent_rating', 'colour', 'outcome']
    hikaru = hikaru[columns]
    danya = danya[columns]
    magnus = magnus[columns]
    nihal = nihal[columns]
    games = pd.concat([hikaru, danya, magnus, nihal], ignore_index=True)
    return games


# Task 3
def countMissing(games):
    '''Return the number of missing values in each column, without edits.'''
    missing = games.isna().sum()
    return missing

def checkRatings(games):  
    '''Count invalid ratings without changing the data.Check non-numeric values, infinity and non-      positive numbers separately.Missing values are counted by countMissing, not as invalid              ratings.No arbitrary upper rating limit is used.'''
    results = []
    for column in ['player_rating', 'opponent_rating']:
        nonNumeric = 0
        infinite = 0
        nonPositive = 0

        for value in games[column]:
            if pd.isna(value):
                continue
            try:
                number = float(value)
            except (ValueError, TypeError):
                nonNumeric = nonNumeric + 1
                continue

            if pd.isna(number):
                nonNumeric = nonNumeric + 1
            elif number == float('inf') or number == -float('inf'):
                infinite = infinite + 1
            elif number <= 0:
                nonPositive = nonPositive + 1

        results.append([column, nonNumeric, infinite, nonPositive])

    checks = pd.DataFrame(results, columns=[
        'column', 'non_numeric', 'infinite', 'non_positive'
    ])
    return checks
