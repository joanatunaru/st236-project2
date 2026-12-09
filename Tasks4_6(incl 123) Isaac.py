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




# Task 4 -- ISAAC 4,5,6

def convertData(games):
    '''
    Converts ratings to their numerical values. Creates a new win column, with 1 representing a win, and 0 for a draw / loss.
    Also creates a new colour column, with 1 for white and 0 for black.
    '''

    games = games.copy()

    # Convert ratings to numeric
    games['player_rating'] = pd.to_numeric(games['player_rating'], errors='coerce')
    games['opponent_rating'] = pd.to_numeric(games['opponent_rating'], errors='coerce')

    # Create win & colour column: 1 for win / white, 0 for draw & loss / black
    games['win'] = (games['outcome'] == 'Win').astype(int)
    games['colour'] = games['colour'].replace({'White': 1, 'Black': 0})

    return games

def removeDuplicates(games):
    '''
    Removes duplicate games, identified by matching player + game_id, using the drop_duplicates method.
    Counts duplicates by noting the difference between our games data before removing duplicates vs afterwards.
    '''

    # Count duplicates before removal
    rows_before = len(games)

    # Remove duplicates keeping first occurrence of each
    games = games.drop_duplicates(subset=['player', 'game_id'], keep='first')

    # Count & print
    rows_after = len(games)
    duplicates_removed = rows_before - rows_after
    print(duplicates_removed)

    return games

def calculateStreaks(games):
    '''
    Creates a new column to log 'streaks', a counter incrementing by +1 on each win from 0, and resetting back to 0 on a loss / draw.
    Also reports the longest streak for each player.
    '''

    games = games.copy()

    # Sort by player and game_number for chronological order
    games = games.sort_values(['player', 'game_number']).reset_index(drop=True)

    # Set streak column to 0
    games['streak'] = 0

    # Calculate streaks for each player
    for player in games['player'].unique():
        player_mask = games['player'] == player
        player_indices = games[player_mask].index

        current_streak = 0

        for idx in player_indices:
            if games.loc[idx, 'win'] == 1:
                # Increment streak by +1
                current_streak += 1
            else:
                # Draw or loss we reset streak to 0
                current_streak = 0

            games.loc[idx, 'streak'] = current_streak

        # Print longest streak for this player
        longest = games.loc[player_indices, 'streak'].max()
        print(f"{player}: longest winning streak = {longest}")

    return games