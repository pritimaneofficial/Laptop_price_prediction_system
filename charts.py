import pandas as pd
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("dataset/laptop_data.csv")

# Remove unwanted column
if "Unnamed: 0" in df.columns:
    df.drop("Unnamed: 0", axis=1, inplace=True)

# Rename price column
if "Price_euros" in df.columns:
    df.rename(columns={"Price_euros": "Price"}, inplace=True)

# Convert RAM
df["Ram"] = df["Ram"].str.replace("GB", "", regex=False).astype(int)

# -----------------------------
# 1. Price Distribution
# -----------------------------
plt.figure(figsize=(8,5))
plt.hist(df["Price"], bins=30)
plt.title("Laptop Price Distribution")
plt.xlabel("Price")
plt.ylabel("Count")
plt.tight_layout()
plt.savefig("static/images/price_distribution.png")
plt.close()

# -----------------------------
# 2. Company Average Price
# -----------------------------
company_avg = df.groupby("Company")["Price"].mean().sort_values()

plt.figure(figsize=(10,6))
company_avg.plot(kind="barh")
plt.title("Average Laptop Price by Company")
plt.xlabel("Average Price")
plt.tight_layout()
plt.savefig("static/images/company_price.png")
plt.close()

# -----------------------------
# 3. RAM Average Price
# -----------------------------
ram_avg = df.groupby("Ram")["Price"].mean()

plt.figure(figsize=(8,5))
ram_avg.plot(kind="bar")
plt.title("Average Price by RAM")
plt.xlabel("RAM (GB)")
plt.ylabel("Average Price")
plt.tight_layout()
plt.savefig("static/images/ram_price.png")
plt.close()

print("Charts created successfully!")