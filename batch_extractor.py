import os
import glob
import scipy.io as sio
import numpy as np
import pandas as pd
from scipy.stats import kurtosis, skew

# 1. Force Python to focus on your current folder path
script_dir = os.path.dirname(os.path.abspath(__file__))
OUTPUT_CSV = os.path.join(script_dir, "bearing_lifecycle_features.csv")

print("Initializing Batch Feature Extractor...")

# 2. Find and sort all .mat files chronologically
# This assumes your files are named sequentially (e.g., by timestamps)
mat_files = sorted(glob.glob(os.path.join(script_dir, "*.mat")))
print(f"Found {len(mat_files)} total .mat files to process.\n")

all_extracted_features = []

# 3. Process every single file in a loop
for idx, file_path in enumerate(mat_files):
    file_name = os.path.basename(file_path)
    print(f"[{idx+1}/{len(mat_files)}] Processing: {file_name}...")
    
    try:
        # Load the dictionary matrix
        mat_data = sio.loadmat(file_path)
        
        # Guard clause: make sure the file actually has vibration data
        if 'vibration' not in mat_data:
            print(f"⚠️ Skipping {file_name}: 'vibration' array key missing.")
            continue
            
        vibration_signal = mat_data['vibration'].flatten()
        
        # Overall energy level metric (Root Mean Square)
        rms = np.sqrt(np.mean(vibration_signal**2))
        
        # Structural impact metric (Kurtosis)
        # Healthy bearings cluster right around 3.0
        kurt = kurtosis(vibration_signal, fisher=False)
        
        # Symmetry metric (Skewness)
        skw = skew(vibration_signal)
        
        # Peak-to-average metric (Crest Factor)
        peak = np.max(np.abs(vibration_signal))
        crest_factor = peak / rms if rms > 0 else 0
        
        # Rotational speed calculation (if tachometer data exists)
        avg_rpm = np.nan
        if 'tach' in mat_data and len(mat_data['tach']) > 1:
            tach_deltas = np.diff(mat_data['tach'].flatten())
            # Converts time delta per pulse into Revolutions Per Minute
            avg_rpm = 60.0 / np.mean(tach_deltas)

        # Store the extracted structural features as a clean row
        all_extracted_features.append({
            "File_Name": file_name,
            "Sequence_Order": idx,
            "RMS": rms,
            "Kurtosis": kurt,
            "Skewness": skw,
            "Crest_Factor": crest_factor,
            "RPM": avg_rpm
        })
        
    except Exception as e:
        print(f"❌ Critical error parsing {file_name}: {e}")
        continue

# 4. Save everything to a structured dataset sheet
if all_extracted_features:
    df_features = pd.DataFrame(all_extracted_features)
    df_features.to_csv(OUTPUT_CSV, index=False)
    print(f"\n🎉 Progress complete! Saved 100+ files into 1 compressed sheet: '{os.path.basename(OUTPUT_CSV)}'")
else:
    print("\n❌ No features extracted. Ensure your .mat files are in this exact folder.")