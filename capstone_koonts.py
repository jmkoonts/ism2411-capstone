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

# Checking for duplicated data
print("\nExact duplicates: ", df.duplicated().sum())
print("Diplicate Load IDs: ", df["Loan ID"].duplicated().sum())

# Checking industry to spot the mispells
ind_clean = df["Industry"].str.strip().str.title()
print("\nIndustry value counts after strip/title:")
print(ind_clean.value_counts())

# Cheack the bad dates that dont parsing
parsed_dates = pd.to_datetime(df["Application Date"], errors = "coerce")
print("\nUnparseable Dates (excluding original NaNs):")
print(df.loc[df["Application Date"].notna() & parsed_dates.isna(), "Application Date"].value_counts())

#Running code shows the dates are really messed up and in diferent formats

# Check loan amount, stripping the formating that makes the data a string 
print("------------------------------")
loan_amt = df["Loan Amount"].str.replace("$", "", regex = False).str.replace(",", "", regex = False).astype(float)
print("n\Loan Amount describe: ")
print(loan_amt.describe())
