import os
import time
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import streamlit as st

# 1. Page Configuration & Title
st.set_page_config(page_title="Bearing Digital Twin", page_icon="🏭", layout="wide")
st.title("🏭 Ball Bearing Anomaly Tracking Digital Twin")
st.markdown("---")

# 2. Paths and Data Loading
script_dir = os.path.dirname(os.path.abspath(__file__))
FEATURES_CSV = os.path.join(script_dir, "bearing_lifecycle_features.csv")

@st.cache_data
def load_extracted_history():
    if os.path.exists(FEATURES_CSV):
        return pd.read_csv(FEATURES_CSV)
    else:
        st.error(f"Could not find '{os.path.basename(FEATURES_CSV)}'. Please run batch_extractor.py first!")
        return None

df_history = load_extracted_history()

if df_history is not None:
    # 3. Calculate Thresholds from Healthy Baseline (First 15 files of your experiment)
    healthy_phase = df_history[df_history['Sequence_Order'] <= 15]
    
    # Statistical baseline threshold: Mean + 3 Standard Deviations
    rms_threshold = healthy_phase['RMS'].mean() + (3 * healthy_phase['RMS'].std())
    kurt_threshold = healthy_phase['Kurtosis'].mean() + (3 * healthy_phase['Kurtosis'].std())

    # 4. Sidebar Controls for the Digital Twin
    st.sidebar.header("📊 Twin Simulation Controls")
    simulation_speed = st.sidebar.slider("Streaming Speed Interval (seconds)", 0.1, 2.0, 0.5)
    
    # Let user decide which feature to track as the main metric
    selected_metric = st.sidebar.selectbox("Select Core Monitoring Metric", ["RMS", "Kurtosis", "Crest_Factor"])
    chosen_threshold = rms_threshold if selected_metric == "RMS" else (kurt_threshold if selected_metric == "Kurtosis" else df_history["Crest_Factor"].mean() * 1.5)

    # 5. Dashboard Grid Setup (KPI Layout)
    col1, col2, col3 = st.columns(3)
    kpi_status = col1.empty()
    kpi_val = col2.empty()
    kpi_thresh = col3.empty()
    
    chart_placeholder = st.empty()

    # 6. Live Streaming Loop Simulator
    st.subheader("🔴 Live Status & Telemetry Stream")
    
    # Initialize empty tracking DataFrame for the live feed view
    if "live_stream_df" not in st.session_state:
        st.session_state.live_stream_df = pd.DataFrame(columns=df_history.columns)

    # Re-simulate streaming through your historical lifecycle data row by row
    for index, row in df_history.iterrows():
        # Append the new row to simulate an incoming data packet from the lab asset
        current_row = pd.DataFrame([row])
        st.session_state.live_stream_df = pd.concat([st.session_state.live_stream_df, current_row], ignore_index=True)
        
        current_value = row[selected_metric]
        is_anomaly = current_value > chosen_threshold
        
        # Update the layout metrics dynamically
        if is_anomaly:
            kpi_status.metric(label="System Health Status", value="⚠️ ANOMALY ALERT", delta="CRITICAL CONDITION")
        else:
            kpi_status.metric(label="System Health Status", value="🟢 NORMAL", delta="OPERATIONAL")
            
        kpi_val.metric(label=f"Current Live {selected_metric}", value=f"{current_value:.4f}")
        kpi_thresh.metric(label="Configured Operational Limit", value=f"{chosen_threshold:.4f}")
        
        # 7. Build the interactive Plotly live-updating graph
        fig = go.Figure()
        
        # Plot full historical timeline context (faded line)
        fig.add_trace(go.Scatter(
            x=df_history["Sequence_Order"], y=df_history[selected_metric],
            mode='lines', name='Full Run History', line=dict(color='rgba(200, 200, 200, 0.4)', width=1)
        ))
        
        # Plot the active streaming data points
        fig.add_trace(go.Scatter(
            x=st.session_state.live_stream_df["Sequence_Order"], y=st.session_state.live_stream_df[selected_metric],
            mode='lines+markers', name='Live Twin Stream', line=dict(color='#1f77b4', width=2)
        ))
        
        # Draw the safe boundary limit line
        fig.add_shape(
            type="line", x0=0, x1=df_history["Sequence_Order"].max(), y0=chosen_threshold, y1=chosen_threshold,
            line=dict(color="Red", dash="dash", width=2), name="Alarm Limit"
        )
        
        fig.update_layout(
            title=f"Real-Time Bearing Behavior Tracking ({selected_metric})",
            xaxis_title="Time Series File Sequence (Degradation Steps)",
            yaxis_title="Sensor Energy Metric Amplitude",
            hovermode="x unified"
        )

        
        # Render the graph update directly onto the browser window
        chart_placeholder.plotly_chart(fig, use_container_width=True)
        
        # Adjust real-time execution tick rate
        time.sleep(simulation_speed)

    st.success("🏁 Full lifecycle data stream simulation completed!")