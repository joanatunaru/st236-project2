import pandas as pd
def investigate_streaks(df, task_9_function, n_simulations=10000):
    '''
    Looks at the win streaks 
    '''
    df = df.copy()
    df['ratingDiff'] = df['OwnRating'] - df['OpponentRating']
    bins = [-float('inf'), 0, 400, 800, 1200, float('inf')]
    labels = ['Group 1', 'Group 2', 'Group 3', 'Group 4', 'Group 5']

    df['ratingGroup'] = pd.cut(df['ratingDiff'], bins=bins, labels=labels)
    groupProb = df.groupby('ratingGroup')['win'].mean() #need name of win column
    df['winProb'] = df['ratingGroup'].map(groupProb)
    for player, player_df in df.groupby('Player'): 
        player_df = player_df.sort_values('GameNumber')
        longStreak = player_df['streak'].max()
        probList = player_df['winProb'].tolist()
        simulate = [task_9_function(probList) for _ in range(n_simulations)]
        ratio = sum(s>= longStreak for s in simulate) / n_simulations



    
