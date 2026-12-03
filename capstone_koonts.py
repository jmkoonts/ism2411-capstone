#------------------------------------
# Capstone Data Analysis Project
# Author: Jacob Koonts
#------------------------------------

import pandas as pd

# Setting up my data to work with
DATA_FILE = "data/capstone_finance.csv"
df = pd.read_csv(DATA_FILE)

#Making a summary of the data to know what Im working with
print("Shape: ", df.shape)
print("\nFirst 5 Rows: ")
print(df.head())
print("\nInfo: ")
df.info()
print("\nMissing Values: ")
print(df.isnull().sum())
print("\nSummary Stats: ")
print(df.describe())

# Checking unique Values in Columns
for col in df.select_dtypes(include = "object").columns:
    if df[col].nunique() < 20:
        print(f"\nValue Counts for {col}:")
        print(df[col].value_counts(dropna = False))

