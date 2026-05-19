# 🏭 Ball Bearing Digital Twin Pipeline & Real-Time Anomaly Dashboard

An end-to-end predictive maintenance Digital Twin framework built in Python to monitor ball bearing structural health degradation using laboratory vibration and tachometer telemetry.

##  Project Architecture
1. **Data Ingestion**: Parses high-frequency raw vibration time-series data from laboratory `.mat` structures.
2. **Feature Engineering**: Slides a time-domain window over raw waveforms to extract high-value degradation indicators including Root Mean Square (RMS), Kurtosis, Skewness, and Crest Factor.
3. **Statistical Predictive Analytics**: Computes a dynamic statistical baseline threshold using a healthy phase baseline to flag unexpected signal energy spikes.
4. **Live Digital Twin UI**: Streams condensed operational metrics through an interactive dashboard built on Streamlit and Plotly.

##  Tech Stack & Dependencies
* **Core Language**: Python 3.x
* **Data Processing**: SciPy, NumPy, Pandas
* **Visualization Engine**: Plotly, Matplotlib
* **Dashboard Server**: Streamlit

##  How to Run Locally

1. Clone this repository to your workspace.
2. Place your raw `.mat` telemetry data inside the directory.
3. Extract features across your operational batch files:
   ```bash
   python batch_extractor.py
