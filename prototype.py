import os
import scipy.io as sio
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import kurtosis

# 1. Mute internal library math/precision warnings in Command Prompt
import warnings
warnings.filterwarnings("ignore")

# 2. Force Python to find the file in the exact folder where this script lives
script_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(script_dir, 'data-20130307T015746Z.mat')

print(f"Looking for data file at: {file_path}")

try:
    # 3. Load your file locally using the full absolute path
    mat_data = sio.loadmat(file_path)
    vibration = mat_data['vibration'].flatten()
    print(f"Successfully loaded data! Total vibration samples: {len(vibration)}")

    # 4. Chop the data into chunks of 5,000 readings and calculate health metrics
    chunk_size = 5000
    kurtosis_values = []

    for i in range(0, len(vibration), chunk_size):
        chunk = vibration[i : i + chunk_size]
        if len(chunk) == chunk_size:
            # Healthy bearings have a kurtosis of around 3. Broken ones spike much higher!
            kurt_v = kurtosis(chunk, fisher=False) 
            kurtosis_values.append(kurt_v)

    # 5. Plot the results to see your bearing's health over time
    plt.figure(figsize=(10, 4))
    plt.plot(kurtosis_values, marker='o', color='blue', label='Bearing Kurtosis')
    plt.axhline(y=3.0, color='green', linestyle='--', label='Healthy Baseline (Value = 3)')
    
    # Extracts just the file name out of the long path for a clean title
    plt.title(f"Digital Twin Brain Check: {os.path.basename(file_path)}") 
    plt.xlabel("Time (Data Chunks)")
    plt.ylabel("Health Indicator (Kurtosis)")
    plt.legend()
    plt.grid(True)

    # 6. Save the plot securely inside your project folder
    output_image_path = os.path.join(script_dir, 'twin_health_check.png')
    plt.savefig(output_image_path)
    print(f"Success! Check your folder for '{os.path.basename(output_image_path)}'.")

except FileNotFoundError:
    print("\n❌ Error: Still cannot find the file.")
    print("Please make sure 'data-20130307T015746Z.mat' is spelled correctly and sitting in the exact same directory as this script.")
except Exception as e:
    print(f"\n❌ An unexpected error occurred: {e}")