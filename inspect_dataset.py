import os
import pandas as pd
import kagglehub

dataset_path = kagglehub.dataset_download("ahsanneural/synthetic-it-support-tickets")

print("Dataset downloaded/cached at:")
print(dataset_path)

print("\nFiles found:")

for root, dirs, files in os.walk(dataset_path):
    for file in files:
        full_path = os.path.join(root, file)
        print(full_path)

        if file.endswith(".csv"):
            print("\nCSV columns preview:")
            df = pd.read_csv(full_path, nrows=5)
            print(df.columns.tolist())
            print(df.head().to_string())