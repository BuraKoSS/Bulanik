"""
UCI Wine Quality Dataset - Exploratory Data Analysis Script
Inspects red, white, and combined datasets to determine exact distributions,
correlations, and quantiles for Mamdani FIS membership function design.
"""
import os
import json
import pandas as pd
import numpy as np

DATA_DIR = "/home/antigravity/wine-fuzzy-mamdani/data"
red = pd.read_csv(os.path.join(DATA_DIR, "winequality-red.csv"), sep=";")
white = pd.read_csv(os.path.join(DATA_DIR, "winequality-white.csv"), sep=";")

red["type"] = "red"
white["type"] = "white"
combined = pd.concat([red, white], ignore_index=True)

features = ["alcohol", "volatile acidity", "pH", "density", "fixed acidity", "citric acid", "sulphates", "quality"]

def summarize(df, name):
    print(f"\n================ {name} (n={len(df)}) ================")
    stats = df[features].describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95]).T
    print(stats[["min", "5%", "25%", "50%", "mean", "75%", "95%", "max", "std"]].round(4))
    print("\nPearson Correlations with quality:")
    corrs = df.drop(columns=["type"]).corr()["quality"].sort_values(ascending=False)
    print(corrs.round(4))
    print("\nQuality value counts:")
    print(df["quality"].value_counts().sort_index())

summarize(red, "RED WINE")
summarize(white, "WHITE WINE")
summarize(combined, "COMBINED")
