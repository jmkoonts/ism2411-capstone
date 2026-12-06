#------------------------------------
# Capstone Data Analysis Project
# Author: Jacob Koonts
# Date: Fall Semester 2026

# Business Questions:
# 1. How does the default rate change across the credit score tiers, and at what credit score do the defaults spike?
# 2. Which industries generate the highest net profit for the bank and which industries have the largest losses, and highest default rates?
# 3. How do default rates and average profits compare across the different regions in Florida and the size of the business?
# 4. Do higher risk borrowers pay enough extra intrest to cover up the bank's default losses or do high intrest loans still end up being unprofitable?

# AI Disclosure: I used Gemini to look up pandas/matplotlib syntax, weigh missing value handling options, and listing what I used so I can make the AI Disclosure.
#------------------------------------

import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

# ----- 1. LOADING CVS -----

# Setting up my data to work with
DATA_FILE = "data/capstone_finance.csv"
df = pd.read_csv(DATA_FILE)

#Making a summary of the data to know what Im working with
print("------------------------------") # I like to use these to clearly seperate prints
print("Shape: ", df.shape)
print("------------------------------")
print("\nFirst 5 Rows: ")
print(df.head())
print("------------------------------")
print("\nInfo: ")
df.info()
print("------------------------------")
print("\nMissing Values: ")
print(df.isnull().sum())
print("------------------------------")
print("\nSummary Stats: ")
print(df.describe())
print("------------------------------")

# Checking unique Values in Columns
print("------------------------------")
for col in df.select_dtypes(include = "object").columns:
    if df[col].nunique() < 20:
        print(f"\nValue Counts for {col}:")
        print(df[col].value_counts(dropna = False))
        print("------------------------------")

# Checking for duplicated data
print("\nExact duplicates: ", df.duplicated().sum())
print("Diplicate Load IDs: ", df["Loan ID"].duplicated().sum())
print("------------------------------")

# Checking industry to spot the mispells
ind_clean = df["Industry"].str.strip().str.title()
print("\nIndustry value counts after strip/title:")
print(ind_clean.value_counts())
print("------------------------------")
# I would fire whoever made this CSV

# Cheack the bad dates that dont parsing
parsed_dates = pd.to_datetime(df["Application Date"], errors = "coerce")
print("\nUnparseable Dates (excluding original NaNs):")
print(df.loc[df["Application Date"].notna() & parsed_dates.isna(), "Application Date"].value_counts())
print("------------------------------")

#Running code shows the dates are really messed up and in diferent formats

# Check loan amount, stripping the formating that makes the data a string 
loan_amt = df["Loan Amount"].str.replace("$", "", regex = False).str.replace(",", "", regex = False).astype(float)
print("\nLoan Amount describe: ")
print(loan_amt.describe())
print("------------------------------")

# ----- 2. CLEANING DATA -----

# CLEANING THE DATA           (so clean you could eat dinner off it)
#Standardizing column names: Makes them easier to reference in the future when they are the same format
df.columns = df.columns.str.lower().str.replace(" ", "_")
# This changed column names to all use underlines instead of spaces

# Next we need to get rid of the dulicated rows so our data doesnt get skewed
df = df.drop_duplicates()

# All the dates are mixed up with formatting so we are gonna make them all the same
df["application_date"] = pd.to_datetime(df["application_date"], format = "mixed", errors = "coerce")
df = df.dropna(subset = ["application_date"])

# The money columns are strips because of the $ symbol and commas = we need to get rid of that so be able to process data
for col in ["loan_amount", "profit"]:
    df[col] = (
        df[col].str.replace("$", "", regex = False).str.replace(",", "", regex = False)
        .astype(float)
    )

# Now the missing regions: we cant remove everything because we still need the rest of the data in our system so we have to record as unknowns
df["region"] = df["region"].fillna("Unknown").str.strip()

# To fix unknown data on credit scores were taking the average to not skew data
# I was between removing it or doing the average 
# AI acknowledgement: Gemini weighted the diference between making blank or doing the average
df["credit_score"] = df["credit_score"].fillna(df["credit_score"].median())

# Next were gonna remove the weird numbers in employee counts
df = df[df["employees"] != 9999]

# Next up were gonna remove unnessicary spaces and fix capitalization diferences so there is nothing that can be two things because of diferent spelling
df["loan_status"] = df["loan_status"].str.strip().str.title()
df["industry"] = df["industry"].str.strip().str.title()

# Making the typos the same name so they arent recorded as two seperate things
df["industry"] = df["industry"].replace(
    {"Resturants": "Restaurants", "Constrction": "Construction"}

)

# Who wants to see if the code worked? 
# Me obviously so im gonna print it to check the output
print("Cleaned Shape", df.shape)
print("------------------------------")
print("\nClean Missing Values: ")
print(df.isnull().sum())
print("------------------------------")
print("\nClean Industry Counts:")
print(df["industry"].value_counts())
print("------------------------------")

# ----- 3. DERIVED COLUMNS -----

# Making columns
df["month"] = df["application_date"].dt.month
df["quarter"] = df["application_date"].dt.quarter
df["is_default"] = (df["loan_status"] == "Default").astype(int)

# Grouping scores into tiers
df["credit_tier"] = pd.cut(
    df["credit_score"],
    bins = [0, 579, 669, 739, 850], 
    labels = ["Poor (<580)", "Fair (580-669)", "Good (670-739)", "Excellent (740+)"]
)

# Grouping business sizes by the amount of employees
df["business_size"] = pd.cut(
    df["employees"],
    bins = [-1, 4, 19, 1000],
    labels = ["Micro (0-4)", "Small (5-19)", "Medium (20+)"]
)

# Grouping intrest rates into price tiers
df["rate_tier"] = pd.cut(
    df["interest_rate"],
    bins = [0, 8.5, 11.5, 25],
    labels = ["Low (<=8.5%)", "Medium (8.5-11.5%)", "High (>11.5%)"]
)

# ----- 4. Descriptive Summary -----

print("\nDescriptive Stats Cleaned:")
print(df.describe())
print("------------------------------")
print(f"Overall Default Rate: {df['is_default'].mean():.2%}")
print(f"Total Net Portfolio Profit: ${df['profit'].sum():,.2f}")
print("------------------------------")

# ----- 5. BUSINESS QUESTION 1 -----

# Question 1: How does the default rate change across the credit score tiers,
# and at what credit score do the defaults spike?
q1_summary = df.groupby("credit_tier", observed = False).agg(
    loan_count = ("loan_id", "count"),
    default_rate = ("is_default", "mean"),
    avg_profit = ("profit", "mean")
)

q1_summary["default_pct"] = q1_summary["default_rate"] * 100
print("\nQuestion 1 - Default Rate by Credit Tiers:")
print(q1_summary)
print("------------------------------")
# Running this discovered that "Fair" credit and below are averaging us losses and good and excellent are profiting

# Displaying the data by making a bar plot
plt.figure(figsize = (8,5))
sns.barplot(x = q1_summary.index, y = q1_summary["default_pct"])
plt.title("Loan Default Rate by Credit Score Tiers")
plt.xlabel("Credit Score Tier")
plt.ylabel("Default Rate (%)")
plt.tight_layout()
plt.savefig("charts/q1_credit_tier_defaults.png", dpi = 300, bbox_inches = "tight")
plt.show()

# CHART FINDINGS - QUESTION 1
# Each credit group roughtly doubles going from Excellent credit to Poor with Excellent rates being around 3.4% and Poor being significantly higher at around 27.5%.
# This shows the credit score has a HUGE impact on the defaults

# ----- 6. BUSINESS QUESTION 2 -----
# Question 2: Which industries generate the highest net profit for the bank
# and which industries have the largest losses, and highest default rates?

q2_summary = df.groupby("industry").agg(
    loan_count = ("loan_id", "count"),
    default_rate = ("is_default", "mean"), 
    total_profit = ("profit", "sum")
).sort_values("total_profit", ascending = False)
q2_summary["default_pct"] = q2_summary["default_rate"] * 100
# Grouped data together that is needed for next chart
print("\nQuestion 2 - Profit and Default Rate By Industry:")
print(q2_summary)
print("------------------------------")

# Graph time
plt.figure(figsize = (10, 5))
colors = ["#2e7d32" if val >= 0 else "#c62828" for val in q2_summary["total_profit"]]
plt.bar(q2_summary.index, q2_summary["total_profit"], color = colors)
plt.axhline(0, color = "black", linewidth = 0.8)
plt.title("Total Net Profit by Industry ($)")
plt.xlabel("Industry")
plt.ylabel("Total Net Profit ($)")
plt.xticks(rotation = 30, ha = "right")
plt.tight_layout()
plt.savefig("charts/q2_industry_profit.png", dpi = 150, bbox_inches = "tight")
plt.show()
# CHART FINDINGS - QUESTION 2
# These finding are actually super intresting to me. The industry that the loans are for seem to have a strong corilation to the ability to repay
# From a business perspective I would cut off all resturant loans because they have a huge negative net profit
# Leading sectors for profits are: Technology ($1,920,420.64), Professional Services ($1,649,215.04), and Heathcare ($1,378,169.48)
# The most unprofitable are: Resturants ($-4,555,808.39), construction ($-835,740.94), and retail ($-793,064.91). Resturants being the main culperate.

# ----- 7. BUSINESS QUESTION 3 & 4 -----
from matplotlib.ticker import FuncFormatter

# Question 3: How do default rates and average profits compare across the 
# different region in Florida and the size of the business?
q3_region = df.groupby("region").agg(
    loan_count = ("loan_id", "count"), 
    default_rate = ("is_default", "mean"), 
    avg_profit = ("profit", "mean")
)
q3_size = df.groupby("business_size", observed = False).agg(
    loan_count = ("loan_id", "count"),
    default_rate = ("is_default", "mean"), 
    avg_profit = ("profit", "mean")
)

print("\nQuestion 3A - Region Comparison:")
print(q3_region)
print("\nQuestion 3B/Q4 - Business Size Comparison:")
print(q3_size)
print("------------------------------")

plt.figure(figsize = (8, 5))
sns.barplot(x = q3_region.index, y = q3_region["default_rate"] * 100)
plt.title("Loan Default Rate by Florida Region")
plt.xlabel("Region")
plt.ylabel("Default Rate (%)")
plt.xticks(rotation = 15)
plt.tight_layout()
plt.savefig("charts/q3_region_default.png", dpi = 150, bbox_inches = "tight")
plt.show()
# CHART FINDINGS - QUESTION 3
# It was very intresting that the highest default rate by region is the Unknown region at (14.84%),
# This to me makes it feel like something is off with how the operations and who gets approved is ran because
# If we are losing money in a location we don't know maybe something is going on there or some type of fraud
# I feel like the unknown should be tranding with the known regions not skewed higher, something is off

# ----- Question 4 -----
# Q4: Do higher risk borrowers pay enough extra intrest to cover up
# the bank's default losses or do high intrest loans still end up being unprofitable?
q4_summary = df.groupby("rate_tier", observed = False).agg(
    loan_count = ("loan_id", "count"),
    avg_credit = ("credit_score", "mean"), 
    default_rate = ("is_default", "mean"), 
    total_profit = ("profit", "sum"),
    avg_profit = ("profit", "mean")
)
print("\nQuestion 4 - Intrest Rate Tiers vs. Default Rate & Net Profit:")
print(q4_summary)
print("------------------------------")

plt.figure(figsize = (8, 5))
colors_q4 = ["#2e7d32" if val >= 0 else "#c62828" for val in q4_summary["total_profit"]]
plt.bar(q4_summary.index, q4_summary["total_profit"], color = colors_q4)
plt.axhline(0, color = "black", linewidth = 0.8)
plt.title("Total Net Profi by Intrest Rate Tier ($)")
plt.xlabel("Intrest Rate Tier")
plt.ylabel("Total Net Profit ($)")
plt.tight_layout()
plt.savefig("charts/q4_rate_tier_profit.png", dpi = 150, bbox_inches = "tight")
plt.show()
# CHART FINDINGS - QUESTION 4
# The chart shows that the high intrest rate loans are very un-profitable, and I think the rate needs to be increased or they need to stop these in the future
# The High intrest rate loans have a total profit of ($-4,278,771.21)
# While the Low intrest rate loans have profits of ($3,191,107.44)
# The medium tier intrest rate loans have slightly negative profits but roughly in the middle when being compared to the high and low

# ----- 8. SAVE CLEAN DATA -----
df.to_csv("data/clean_data.csv", index = False)
print("\nClean data saved to data/clean_data.csv")
print("Capstone Project Complete!!!!")
print("\n------------------------------")