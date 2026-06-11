import time
import random
import os
import csv
import json
import requests
import paho.mqtt.client as mqtt
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# Workspace System Parameters Configuration
THINGSPEAK_WRITE_TOKEN = "YOUR_THINGSPEAK_WRITE_KEY" 
DATA_LOG_FILE_PATH = os.path.join("data", "waste_monitoring_logs.csv")
PLOT_OUTPUT_IMAGE_PATH = os.path.join("outputs", "bin_fill_trends.png")
MQTT_BROKER_HUB = "broker.hivemq.com"
TOPIC_TELEMETRY = "smartbin/node1/data"

TOTAL_CONTAINER_DEPTH_CM = 30.0  # Standard bin framework reference boundary

def evaluate_fill_status(fill_pct):
    """Evaluates logistics collection alerts based on volume percentage levels."""
    if fill_pct >= 80.0:
        return "CRITICAL_ALERT", "⚠️ Bin is nearly full! Dispatch collection truck immediately."
    elif fill_pct >= 50.0:
        return "WARNING_HALF_FULL", "Caution: Bin has crossed the half-full threshold markers."
    else:
        return "NORMAL", "Containment levels within regular operational baseline limits."

def execute_waste_simulation_engine(steps=12):
    """Simulates multi-scenario municipal garbage accumulation patterns across city bins."""
    print("[SYSTEM] Booting Virtual Smart Waste Management & Level Tracking Engine...")
    
    if not os.path.exists("data"): 
        os.makedirs("data")
    if not os.path.exists("outputs"): 
        os.makedirs("outputs")

    csv_headers = ["Timestamp", "Distance_Cm", "Fill_Percentage", "Temperature_C", "Humidity_Pct", "Flag", "Message"]
    
    # FIX: Added explicit UTF-8 encoding configuration to prevent Windows crash on headers initialization
    with open(DATA_LOG_FILE_PATH, mode='w', newline='', encoding='utf-8') as file:
        csv.writer(file).writerow(csv_headers)

    # Initialize standard asynchronous MQTT communication client channels
    mqtt_client = mqtt.Client()
    try:
        mqtt_client.connect(MQTT_BROKER_HUB, 1883, 60)
        mqtt_client.loop_start()
        print(f"[MQTT] Route established to public test broker: {MQTT_BROKER_HUB}")
    except Exception as error:
        print(f"[MQTT] Broker connection bypassed. Error: {error}")

    # Simulated lifecycle behaviors across standard pickup loops
    containment_scenarios = ["Empty Bin", "Progressive Standard Filling", "Nearly Full Boundary", "Full Capacity Overflow"]
    
    for step in range(1, steps + 1):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        active_scenario = containment_scenarios[(step - 1) % len(containment_scenarios)]
        
        print(f"\n--- Simulation Cycle Layer: {step}/{steps} | State Profile Focus: {active_scenario} ---")

        # Set linear air gap spatial parameters based on active context scenario
        if active_scenario == "Empty Bin":
            distance_cm = random.uniform(27.0, 29.5)
            temp = random.uniform(22.0, 25.0)
            humidity = random.uniform(45.0, 50.0)
        elif active_scenario == "Progressive Standard Filling":
            distance_cm = random.uniform(14.0, 18.5)
            temp = random.uniform(26.0, 29.0)
            humidity = random.uniform(55.0, 60.0)
        elif active_scenario == "Nearly Full Boundary":
            distance_cm = random.uniform(5.5, 8.0)
            temp = random.uniform(30.0, 32.5)
            humidity = random.uniform(65.0, 72.0)
        else: # Full Capacity Overflow
            distance_cm = random.uniform(1.0, 4.5)
            temp = random.uniform(33.0, 36.0)
            humidity = random.uniform(75.0, 85.0)

        # Process spatial capacity conversions
        fill_percentage = ((TOTAL_CONTAINER_DEPTH_CM - distance_cm) / TOTAL_CONTAINER_DEPTH_CM) * 100.0
        if fill_percentage < 0.0: 
            fill_percentage = 0.0
            
        flag_status, alert_msg = evaluate_fill_status(fill_percentage)

        print(f"[{timestamp}] Sensors -> Sensor Target Clearance: {distance_cm:.1f} cm | Calculated Fill: {fill_percentage:.1f}%")
        print(f"[{timestamp}] Logistics Analysis -> Environment Metrics Tier: {flag_status}")
        print(f"[{timestamp}] Core Output Notification -> {alert_msg}")

        # FIX: Added explicit UTF-8 encoding here to allow logging of warning emojis safely on Windows
        with open(DATA_LOG_FILE_PATH, mode='a', newline='', encoding='utf-8') as file:
            csv.writer(file).writerow([timestamp, f"{distance_cm:.1f}", f"{fill_percentage:.1f}", f"{temp:.1f}", f"{humidity:.1f}", flag_status, alert_msg])

        # Construct telematics payload packets for transport nodes
        telemetry_payload = {"level": round(fill_percentage, 1), "distance": round(distance_cm, 1), "temp": round(temp, 1), "hum": round(humidity, 1)}
        mqtt_client.publish(TOPIC_TELEMETRY, json.dumps(telemetry_payload))

        # Sync telemetry with ThingSpeak dashboards if channel authentication is available
        if THINGSPEAK_WRITE_TOKEN != "YOUR_THINGSPEAK_WRITE_KEY":
            try:
                cloud_url = f"https://api.thingspeak.com/update?api_key={THINGSPEAK_WRITE_TOKEN}"
                post_payload = {"field1": f"{distance_cm:.1f}", "field2": f"{fill_percentage:.1f}", "field3": f"{temp:.1f}", "field4": f"{humidity:.1f}"}
                requests.post(cloud_url, data=post_payload, timeout=5)
            except Exception as ex:
                print(f"[CLOUD] REST payload integration dropped by edge server: {ex}")

        if step < steps:
            time.sleep(2)  # Accelerated clock tick for terminal output validation

    mqtt_client.loop_stop()

def generate_fill_analysis_plots():
    """Generates high-resolution tracking graphics detailing capacity metrics trends over time."""
    if not os.path.exists(DATA_LOG_FILE_PATH): 
        return
    df = pd.read_csv(DATA_LOG_FILE_PATH)
    if df.empty: 
        return

    plt.figure(figsize=(10, 5))
    plt.plot(df["Timestamp"], df["Fill_Percentage"], marker='o', linestyle='-', color='forestgreen', linewidth=2, label='Current Bin Level')
    plt.axhline(y=80, color='crimson', linestyle='--', alpha=0.8, label='Critical Collection Barrier (80% Limit)')
    plt.axhline(y=50, color='orange', linestyle=':', alpha=0.7, label='Half-Full Target Checkpoint')
    
    plt.title("Smart Waste Disposal Containment Profile & Optimization Analytics", fontsize=12, fontweight='bold')
    plt.xlabel("System Log Processing Timeline Steps")
    plt.ylabel("Computed Fill Ratio Metrics (%)")
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.legend(loc='upper left')
    plt.tight_layout()
    plt.savefig(PLOT_OUTPUT_IMAGE_PATH, dpi=300)
    plt.close()
    print(f"[VISUALIZATION] Logistics tracking summary exported: {PLOT_OUTPUT_IMAGE_PATH}")

if __name__ == "__main__":
    execute_waste_simulation_engine()
    generate_fill_analysis_plots()