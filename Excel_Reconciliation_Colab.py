# Excel Sheet Reconciliation Assignment - Google Colab Version

# Install required packages (run this in Colab once)
!pip install pandas numpy openpyxl matplotlib seaborn scikit-learn rapidfuzz

import pandas as pd
import numpy as np
import time
from itertools import combinations
from rapidfuzz import fuzz
import matplotlib.pyplot as plt
import seaborn as sns
from google.colab import files

# ------------------ Part 0: Upload Excel Files ------------------
print("Please upload your Sheet1.xlsx and Sheet2.xlsx files")
uploaded = files.upload()

# ------------------ Part 1: Data Preparation ------------------
# Load Excel sheets
transactions = pd.read_excel('Sheet1.xlsx')
targets = pd.read_excel('Sheet2.xlsx')

# Handle missing values
transactions.dropna(subset=['Transaction Amount'], inplace=True)
targets.dropna(subset=['Target Amount'], inplace=True)

# Standardize amount formats
transactions['Transaction Amount'] = transactions['Transaction Amount'].replace('[\$,]', '', regex=True).astype(float)
targets['Target Amount'] = targets['Target Amount'].replace('[\$,]', '', regex=True).astype(float)

# Create unique IDs
transactions['ID'] = ['T' + str(i) for i in range(len(transactions))]
targets['ID'] = ['R' + str(i) for i in range(len(targets))]

# ------------------ Part 2: Brute Force Approach ------------------
# Exact matching
exact_matches = pd.merge(transactions, targets, left_on='Transaction Amount', right_on='Target Amount', how='inner')

# Subset sum brute force (small datasets only)
def subset_sum_brute(transactions, target):
    results = []
    for r in range(1, len(transactions)+1):
        for combo in combinations(transactions['Transaction Amount'], r):
            if abs(sum(combo) - target) < 1e-2:
                results.append(combo)
    return results

subset_matches = {t: subset_sum_brute(transactions, t) for t in targets['Target Amount']}

# ------------------ Part 3: Dynamic Programming Approach ------------------
def subset_sum_dp(transactions_list, target):
    n = len(transactions_list)
    dp = [set() for _ in range(int(target)+1)]
    dp[0].add(())
    
    for amount in transactions_list:
        for t in range(int(target), int(amount)-1, -1):
            for subset in dp[t-int(amount)]:
                dp[t].add(subset + (amount,))
    return dp[int(target)]

# ------------------ Part 4: Fuzzy Matching ------------------
# Optional: match description similarity
if 'Description' in targets.columns:
    for target_desc in targets['Description']:
        transactions['similarity'] = transactions['Description'].apply(lambda x: fuzz.ratio(x, target_desc))

# ------------------ Part 5: Performance Analysis ------------------
methods = ['Brute Force', 'Dynamic Programming']
times = []

start = time.time()
subset_sum_brute(transactions, targets['Target Amount'].iloc[0])
times.append(time.time() - start)

start = time.time()
subset_sum_dp(transactions['Transaction Amount'].tolist(), targets['Target Amount'].iloc[0])
times.append(time.time() - start)

# Visualization
sns.barplot(x=methods, y=times)
plt.ylabel('Execution Time (seconds)')
plt.title('Performance Comparison')
plt.show()

# ------------------ Save Results ------------------
exact_matches.to_excel('Exact_Matches.xlsx', index=False)
files.download('Exact_Matches.xlsx')
