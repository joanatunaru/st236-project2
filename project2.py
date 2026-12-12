# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

danya = pd.read_csv(r"C:\Users\Joana\Documents\st236\danya.csv")
hikaru = pd.read_csv(r"C:\Users\Joana\Documents\st236\hikaru.csv")
magnus = pd.read_csv(r"C:\Users\Joana\Documents\st236\magnus.csv")
nihal = pd.read_csv(r"C:\Users\Joana\Documents\st236\nihal.csv")

# Task 1
def loadHikaru(hikaru):
    '''Load the Hikaru CSV and return only rated games.The source file is not changed. Blank lines are skipped by pandas'''
    hikaru = hikaru[hikaru['rated'] == 1].copy()
    return hikaru

# Task 2
def combineGames(hikaru, danya, magnus, nihal):
    '''Combine filtered Hikaru games with the other three rated datasets.Return a new table with common columns.Do not remove duplicates or change the original Hikaru table.'''
    hikaru = hikaru.copy()
    danya = danya[danya['rated'] == 1].copy()
    magnus = magnus[magnus['rated'] == 1].copy()
    nihal = nihal[nihal['rated'] == 1].copy()

    hikaru = hikaru.rename({
        'GameID': 'game_id', 
        'GameNumber': 'game_number',
        'Date': 'date', 
        'Colour': 'colour', 
        'Result': 'outcome',
        'OwnRating': 'player_rating', 
        'OpponentRating': 'opponent_rating'
    }, axis='columns')

    danya = danya.rename({
        'id': 'game_id', 
        'sequence': 'game_number',
        'played_on': 'date', 
        'side': 'colour',
        'rating': 'player_rating', 
        'opponent_elo': 'opponent_rating'
    }, axis='columns')

    magnus = magnus.rename({
        'id': 'game_id', 
        'sequence': 'game_number',
        'played_on': 'date', 
        'side': 'colour',
        'rating': 'player_rating', 
        'opponent_elo': 'opponent_rating'
    }, axis='columns')

    nihal = nihal.rename({
        'game_no': 'game_number', 
        'result': 'outcome'
    }, axis='columns')

    hikaru['player'] = 'Hikaru'
    danya['player'] = 'Danya'
    magnus['player'] = 'Magnus'
    nihal['player'] = 'Nihal'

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
    '''Return number of missing values in each column'''
    missing = games.isna().sum()
    return missing

def checkRatings(games):
    '''Count invalid ratings without changing data we check non-numeric values, infinity and non-positive numbers separately.Missing values are counted by countMissing, not as invalid              ratings.No arbitrary upper rating limit is used.'''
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

#Task 7

hikaru = loadHikaru(hikaru)

games = combineGames(hikaru, danya, magnus, nihal)
games = convertData(games)
games = removeDuplicates(games)
games = calculateStreaks(games)

danya = danya.dropna(how = "all")
hikaru = hikaru.dropna(how = "all")
magnus = magnus.dropna(how = "all")
nihal = nihal.dropna(how = "all")


player_summary = games.groupby("player")["player_rating"].describe()
opponent_summary = games.groupby("player")["opponent_rating"].describe()

print("Player rating summary:")
print(player_summary.round(2))

print("Opponent rating summay:")
print(opponent_summary.round(2))

# %%
games["win"] = (games["outcome"] == "Win").astype(int)

win_probability = games.groupby("player")["win"].mean()
print(win_probability.round(4))

wins_by_colour = games.groupby(["player", "colour"])["win"].sum()

print(wins_by_colour)


# %%
colour_summary = games.groupby(["player", "colour"])["win"].agg(
    games = "count",
    wins = "sum",
    win_proportion = "mean"
)

print(colour_summary.round(4))

proportions = colour_summary["win_proportion"].unstack()

proportions["difference"] = (
    proportions[1] - proportions[0]
)
print(proportions.round(4))

# %%
missing_values = games.groupby("player")[
    ["player_rating", "opponent_rating", "colour", "outcome"]
    ].agg(lambda x: x.isna().sum())

print(missing_values)

# %%
#task8
plt.figure(figsize=(10,6))

sns.kdeplot(
    data = games,
    x = "player_rating",
    hue = "player",
    common_norm = False
)

plt.title("Density of Player Ratings")
plt.xlabel("Player rating")
plt.ylabel("Density")
plt.tight_layout()
plt.show()

# %%
plt.figure(figsize=(10,6))

sns.kdeplot(
    data = games,
    x = "opponent_rating",
    hue = "player",
    common_norm = False
)

plt.title("Density of Opponent Ratings")
plt.xlabel("Opponent rating")
plt.ylabel("Density")
plt.tight_layout()
plt.show()

# %% [markdown]
# 

# %%
#task9
def longest_streak(probs):
    probs = np.asarray(probs, dtype = float)

    if probs.ndim != 1:
        raise ValueError(
            "Probabilities must be 1 dimensional!")
    if (np.any(~np.isfinite(probs))
        or np.any(probs < 0)
        or np.any(probs > 1)):

        raise ValueError(
            "Probabilities must be between 0 ands 1!")

        '''
        we simulate the bernoulli trials
        1 means a win and 0 a loss/draw
        '''
        trials = np.random.binomial(1, probs)
        current_streak = 0
        max_streak = 0

        '''
        we iterate through each simulated game
        '''
        for result in trials:
            if result == 1:
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                current_streak = 0
        return max_streak


    

# %%
def investigate_streaks(games, longest_streak, n_simulations=10000):
    '''
    Looks at the win streaks 
    '''
    games = games.copy()
    games['ratingDiff'] = games['player_rating'] - games['opponent_rating']
    bins = [-float('inf'), 0, 400, 800, 1200, float('inf')]
    labels = ['Group 1', 'Group 2', 'Group 3', 'Group 4', 'Group 5']

    games['ratingGroup'] = pd.cut(games['ratingDiff'], bins=bins, labels=labels)
    groupProb = games.groupby('ratingGroup')['win'].mean() #need name of win column
    games['winProb'] = games['ratingGroup'].map(groupProb)
    for player, player_games in games.groupby('player'): 
        player_games = player_games.sort_values('game_number')
        longStreak = player_games['streak'].max()
        probList = player_games['winProb'].tolist()
        simulate = [longest_streak(probList) for _ in range(n_simulations)]
        ratio = sum(s>= longStreak for s in simulate) / n_simulations


# %%


# %%



