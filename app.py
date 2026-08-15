from flask import Flask, render_template, request
import pandas as pd
import numpy as np
import joblib
import math

app = Flask(__name__)

# ==========================================
# Load Dataset
# ==========================================

df = pd.read_csv("dataset/laptop_data.csv")

# Remove unwanted column
if "Unnamed: 0" in df.columns:
    df.drop("Unnamed: 0", axis=1, inplace=True)

# Rename price column
if "Price_euros" in df.columns:
    df.rename(columns={"Price_euros": "Price"}, inplace=True)

# Convert RAM
df["Ram"] = df["Ram"].str.replace("GB", "")
df["Ram"] = df["Ram"].astype(int)

# Convert Weight
df["Weight"] = df["Weight"].str.replace("kg", "")
df["Weight"] = df["Weight"].astype(float)

# ==========================================
# Load Trained Model
# ==========================================

model = joblib.load("model/laptop_model.pkl")

# ==========================================
# Dropdown Values
# ==========================================

companies = sorted(df["Company"].unique())
types = sorted(df["TypeName"].unique())
cpus = sorted(df["Cpu"].unique())
gpus = sorted(df["Gpu"].unique())
memories = sorted(df["Memory"].unique())
oss = sorted(df["OpSys"].unique())
screen_sizes = sorted(df["Inches"].unique())
screen_resolutions = sorted(df["ScreenResolution"].unique())

# ==========================================
# Helper Functions
# ==========================================

def fetch_processor(cpu):
    if "Intel Core i7" in cpu:
        return "Intel Core i7"
    elif "Intel Core i5" in cpu:
        return "Intel Core i5"
    elif "Intel Core i3" in cpu:
        return "Intel Core i3"
    elif "AMD" in cpu:
        return "AMD"
    else:
        return "Other Intel"


def fetch_gpu(gpu):
    return gpu.split()[0]


def categorize_os(os_name):
    if "Windows" in os_name:
        return "Windows"
    elif "Mac" in os_name:
        return "Mac"
    elif "Linux" in os_name:
        return "Linux"
    else:
        return "Other"


def calculate_storage(memory):

    memory = str(memory)
    memory = memory.replace(".0", "")
    memory = memory.replace("GB", "")
    memory = memory.replace("TB", "000")

    ssd = 0
    hdd = 0

    if "SSD" in memory:
        ssd = int(memory.split("SSD")[0].split()[-1])

    if "HDD" in memory:
        hdd = int(memory.split("HDD")[0].split()[-1])

    return ssd, hdd


def calculate_ppi(resolution, inches):

    touchscreen = 1 if "Touchscreen" in resolution else 0
    ips = 1 if "IPS" in resolution else 0

    resolution = resolution.split()[-1]

    x = int(resolution.split("x")[0])
    y = int(resolution.split("x")[1])

    ppi = math.sqrt((x ** 2) + (y ** 2)) / float(inches)

    return touchscreen, ips, ppi
# ==========================================
# Home Route
# ==========================================

@app.route("/")
def home():

    return render_template(
        "index.html",
        companies=companies,
        types=types,
        cpus=cpus,
        gpus=gpus,
        memories=memories,
        oss=oss,
        screen_sizes=screen_sizes,
        screen_resolutions=screen_resolutions,
        prediction=None
    )
# ==========================================
# Prediction Route
# ==========================================

@app.route("/predict", methods=["POST"])
def predict():

    try:

        company = request.form["Company"]
        typename = request.form["TypeName"]
        cpu = request.form["Cpu"]
        ram = int(request.form["Ram"])
        memory = request.form["Memory"]
        gpu = request.form["Gpu"]
        os_name = request.form["OpSys"]
        weight = float(request.form["Weight"])
        inches = float(request.form["Inches"])
        resolution = request.form["ScreenResolution"]

        # Feature Engineering
        cpu_brand = fetch_processor(cpu)
        gpu_brand = fetch_gpu(gpu)
        os = categorize_os(os_name)

        touchscreen, ips, ppi = calculate_ppi(
            resolution,
            inches
        )

        ssd, hdd = calculate_storage(memory)

        # Create DataFrame exactly like training model
        features = pd.DataFrame([{
            "Company": company,
            "TypeName": typename,
            "CPU Brand": cpu_brand,
            "GPU Brand": gpu_brand,
            "OS": os,
            "Ram": ram,
            "Weight": weight,
            "Touchscreen": touchscreen,
            "IPS": ips,
            "PPI": ppi,
            "SSD": ssd,
            "HDD": hdd
        }])

        # Predict
        prediction = np.exp(model.predict(features)[0])
        print("Prediction:", prediction)

        return render_template(
            "index.html",
            companies=companies,
            types=types,
            cpus=cpus,
            gpus=gpus,
            memories=memories,
            oss=oss,
            screen_sizes=screen_sizes,
            screen_resolutions=screen_resolutions,
            prediction=round(prediction, 2)
        )

    except Exception as e:

        return render_template(
            "index.html",
            companies=companies,
            types=types,
            cpus=cpus,
            gpus=gpus,
            memories=memories,
            oss=oss,
            screen_sizes=screen_sizes,
            screen_resolutions=screen_resolutions,
            prediction=f"Error: {e}"
        )
# ==========================================
# Run Flask Application
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)