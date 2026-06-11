#include <WiFi.h>
#include <PubSubClient.h>
#include "DHT.h"

// Core Hardware Pinout Definitions [cite: 2333, 2334, 2335]
#define TRIG_PIN 5
#define ECHO_PIN 18
#define DHTPIN 4
#define DHTTYPE DHT11

// Network Infrastructure Identification Settings [cite: 2338, 2339]
const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
const char* MQTT_BROKER_HOST = "broker.hivemq.com"; // Public Broker Hub [cite: 2340]

// Container Spatial Dimensions Constraints [cite: 2362]
const float CONTAINER_MAX_DEPTH_CM = 30.0; // Total height from lid to empty floor [cite: 2362]

DHT dhtSensor(DHTPIN, DHTTYPE);
WiFiClient internetLinkClient;
PubSubClient mqttClient(internetLinkClient);

unsigned long lastTelemetryTimestamp = 0;

void setup() {
    Serial.begin(115200);
    
    pinMode(TRIG_PIN, OUTPUT); [cite: 2346]
    pinMode(ECHO_PIN, INPUT); [cite: 2347]
    
    dhtSensor.begin(); [cite: 2351]
    initializeWiFiConnection();
    mqttClient.setServer(MQTT_BROKER_HOST, 1883); [cite: 2350]
}

void initializeWiFiConnection() {
    Serial.printf("\n[NET] Establishing wireless link to terminal: %s\n", WIFI_SSID);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD); [cite: 2348]
    while (WiFi.status() != WL_CONNECTED) {
        delay(500); [cite: 2349]
        Serial.print(".");
    }
    Serial.printf("\n[NET] Device online. Assigned IP: %s\n", WiFi.localIP().toString().c_str());
}

void maintainBrokerLink() {
    while (!mqttClient.connected()) { [cite: 2353]
        Serial.println("[MQTT] Connecting to messaging broker backend...");
        if (mqttClient.connect("ESP32SmartWasteBinNode")) { [cite: 2353]
            Serial.println("[MQTT] Node connected successfully to broker topology.");
        } else {
            delay(2000);
        }
    }
}

void loop() {
    if (!mqttClient.connected()) { [cite: 2355]
        maintainBrokerLink();
    }
    mqttClient.loop();

    // Trigger sonic pulse to clear tracking plane [cite: 2356]
    digitalWrite(TRIG_PIN, LOW); [cite: 2357]
    delayMicroseconds(2); [cite: 2357]
    digitalWrite(TRIG_PIN, HIGH); [cite: 2358]
    delayMicroseconds(10); [cite: 2358]
    digitalWrite(TRIG_PIN, LOW); [cite: 2359]

    // Read response pulse width length 
    long returnPulseDuration = pulseIn(ECHO_PIN, HIGH); [cite: 2360]
    
    // Calculate distance based on speed of sound (0.034 cm/us) 
    float measuredDistanceCm = (returnPulseDuration * 0.034) / 2; [cite: 2361]
    
    // Boundary filter constraint limits
    if (measuredDistanceCm > CONTAINER_MAX_DEPTH_CM) {
        measuredDistanceCm = CONTAINER_MAX_DEPTH_CM;
    }

    // Convert raw linear space into capacity percentages [cite: 2362]
    float fillPercentage = ((CONTAINER_MAX_DEPTH_CM - measuredDistanceCm) / CONTAINER_MAX_DEPTH_CM) * 100.0; [cite: 2362]
    if (fillPercentage < 0.0) fillPercentage = 0.0;

    // Capture environmental decomposition indicators 
    float coreTemp = dhtSensor.readTemperature(); [cite: 2363]
    float coreHumid = dhtSensor.readHumidity(); [cite: 2364]

    // Post data packages to broker endpoints at 5-second hold intervals [cite: 2370]
    if (millis() - lastTelemetryTimestamp > 5000) { [cite: 2370]
        char jsonOutputString[256];
        snprintf(jsonOutputString, sizeof(jsonOutputString), 
                 "{\"level\":%.1f,\"distance\":%.1f,\"temp\":%.1f,\"hum\":%.1f}", 
                 fillPercentage, measuredDistanceCm, coreTemp, coreHumid); [cite: 2367]
                 
        mqttClient.publish("smartbin/node1/data", jsonOutputString); [cite: 2368]
        
        // Push standalone critical flags if upper containment bounds drop below limits 
        if (fillPercentage > 80.0) { [cite: 2369]
            mqttClient.publish("smartbin/node1/alert", "Bin Full!"); [cite: 2369]
        }
        
        lastTelemetryTimestamp = millis();
        Serial.printf("[EDGE] Volume fill: %.1f%% | Target clearance distance: %.1f cm\n", fillPercentage, measuredDistanceCm);
    }
}