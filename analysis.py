import pandas as pd


df_song = pd.read_json("lieder_datenbank.json")

#print(df_song.head())

df_song = df_song['melodie']

print(df_song.head())