/*
  Smart Energy Monitoring and Anomaly Detection — ESP32 firmware

  ── SET THIS FIRST ──────────────────────────────────────────────────────
  MODE 0 = both loads at once (needs TWO ACS712: bulb on GPIO35, fan on GPIO32)
  MODE 1 = bulb only  (one ACS712 in the 230 V bulb circuit, signal on GPIO35)
  MODE 2 = fan only   (one ACS712 in the 12 V fan circuit,  signal on GPIO35)
  With one ACS712: switch EVERYTHING off, move the sensor's power side to the
  other circuit, change MODE, re-upload. The signal wire stays on GPIO35.
  Only the device being measured is sent; the other shows "Offline" on the
  dashboard after 60 s (no made-up readings).

  USE_HTTP      true  = POST readings straight to the laptop on the local Wi-Fi
                        (laptop runs: python run_all.py --lan)
                false = publish via MQTT through broker.hivemq.com (needs internet)
  USE_TEST_DATA true  = no sensors needed: sends realistic fake fan + bulb
                        readings, with a short fault every ~5 minutes, to test
                        the whole pipeline. Set false once sensors are wired.

  Two loads, three sensors:
    230 V bulb : ZMPT101B (voltage, GPIO34) + ACS712 (current, GPIO35)
    12 V fan   : ACS712 (current, GPIO32); voltage = measured supply value below

  Every PUBLISH_INTERVAL_MS it publishes ONE JSON message per device to MQTT,
  in the format mqtt_receiver.py expects:
    {"device_id":"bulb-230v","voltage":229.8,"current":0.262,"power":60.2,"energy":1.234}
    {"device_id":"fan-12v","voltage":12.0,"current":0.381,"power":4.6,"energy":0.091}

  Wiring notes
    * Use only ADC1 pins (GPIO32–39): ADC2 pins stop working while Wi-Fi is on.
    * ACS712 runs on 5 V, so its output can go above 3.3 V. Put a divider on each
      ACS712 OUT (e.g. 10k top / 20k bottom = ratio 0.667) and set ACS_DIVIDER_RATIO.
    * Boot the ESP32 with the FAN SWITCHED OFF: the fan sensor's zero point is
      measured at start-up (DC current has no midpoint to remove, unlike AC).
    * The bulb's ACS712 and the ZMPT101B carry mains: keep them in a closed box.

  Wi-Fi name/password are in secrets.h (not committed to GitHub).
*/

#include <WiFi.h>
#include <HTTPClient.h>
#include <PubSubClient.h>
#include <math.h>
#include "secrets.h"

const int MODE = 2;   // 0 = both, 1 = bulb only, 2 = fan only

// ── How readings reach the laptop ───────────────────────────────────────
const bool  USE_HTTP      = true;
const bool  USE_TEST_DATA = true;            // false once the sensors are connected
// Laptop's IP on the same Wi-Fi: run `ipconfig` on the laptop, use the
// "IPv4 Address" of the Wi-Fi adapter (Streamlit also prints it as "Network URL").
const char* LAPTOP_IP     = "192.168.1.110";
const int   API_PORT      = 8000;
const char* API_KEY       = "demo-key-change-me";   // must match IOT_API_KEY on the laptop

// ── MQTT: keep consistent with mqtt_receiver.py ─────────────────────────
const char* MQTT_SERVER = "broker.hivemq.com";
const int   MQTT_PORT   = 1883;
const char* MQTT_TOPIC  = "student/energy-monitor/demo-2026";

const char* BULB_ID = "bulb-230v";   // these ids give the right name/icon
const char* FAN_ID  = "fan-12v";     // on the dashboard

const unsigned long PUBLISH_INTERVAL_MS = 2000;

// ── Pins (ADC1 only) ─────────────────────────────────────────────────────
const int ZMPT_PIN     = 34;   // bulb voltage
// With one ACS712 (MODE 1 or 2) its signal is always on GPIO35.
const int ACS_BULB_PIN = 35;                     // bulb current (AC)
const int ACS_FAN_PIN  = (MODE == 0) ? 32 : 35;  // fan current (DC)
const bool MEASURE_BULB = (MODE == 0 || MODE == 1);
const bool MEASURE_FAN  = (MODE == 0 || MODE == 2);

// ── Bulb voltage: ZMPT101B (your provisional calibration at 225 V) ───────
const double ZMPT_NOISE_RMS_COUNTS     = 17.0;
const double ZMPT_VOLTS_PER_COUNT      = 1.29;
const double ZMPT_NO_SIGNAL_COUNTS     = 35.0;

// ── Current: ACS712 ──────────────────────────────────────────────────────
// Sensitivity at the ACS712 output: 5 A module = 185 mV/A,
// 20 A = 100 mV/A, 30 A = 66 mV/A. The 5 A module is best for these loads.
const double ACS_MV_PER_A       = 185.0;
const double ACS_DIVIDER_RATIO  = 0.667;   // divider on OUT; 1.0 if none
// Fine-tune each sensor against a multimeter: true amps / shown amps.
const double BULB_CURRENT_CAL   = 1.00;
const double FAN_CURRENT_CAL    = 1.00;
// Readings below this are noise, sent as 0 A (stops a "ghost" 5–10 W when off).
const double BULB_MIN_AMPS      = 0.05;
const double FAN_MIN_AMPS       = 0.03;
// AC current noise floor (RMS, in mV at the pin) with the bulb OFF.
// Read it from the Serial Monitor ("bulb Irms raw") and put it here.
const double BULB_NOISE_RMS_MV  = 0.0;

// ── Fan voltage ──────────────────────────────────────────────────────────
// Measure your 12 V battery/SMPS with a multimeter and enter it here.
const double FAN_SUPPLY_VOLTS   = 12.0;

// ── Sampling ─────────────────────────────────────────────────────────────
const int          AC_SAMPLES     = 1000;   // 1000 x 200 us = 200 ms = 10 mains cycles
const unsigned int AC_INTERVAL_US = 200;
const int          DC_SAMPLES     = 500;    // averaged, smooths out fan ripple

WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

double fanZeroMv = 0.0;                     // measured at boot
double bulbEnergyWh = 0.0, fanEnergyWh = 0.0;
unsigned long lastPublishMs = 0, lastEnergyMs = 0;

void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.print("\nWi-Fi connected, IP: ");
  Serial.println(WiFi.localIP());
}

void connectMQTT() {
  while (!mqtt.connected()) {
    String clientId = "ESP32-energy-";
    clientId += String((uint32_t)ESP.getEfuseMac(), HEX);
    Serial.print("Connecting to MQTT...");
    if (mqtt.connect(clientId.c_str())) {
      Serial.println("connected");
    } else {
      Serial.print("failed, state = ");
      Serial.println(mqtt.state());
      delay(2000);
    }
  }
}

// Samples bulb voltage (counts) and bulb current (mV) together over 10 cycles.
// Variance = RMS of the AC part, so each sensor's DC midpoint drops out.
void readBulb(double &vRmsCounts, double &iRmsMv) {
  double sv = 0, svv = 0, si = 0, sii = 0;
  unsigned long next = micros();
  for (int k = 0; k < AC_SAMPLES; k++) {
    while ((long)(micros() - next) < 0) { }
    next += AC_INTERVAL_US;
    double v = analogRead(ZMPT_PIN);
    double i = analogReadMilliVolts(ACS_BULB_PIN);   // factory-calibrated mV
    sv += v; svv += v * v;
    si += i; sii += i * i;
  }
  double mv = sv / AC_SAMPLES, mi = si / AC_SAMPLES;
  vRmsCounts = sqrt(fmax(0.0, svv / AC_SAMPLES - mv * mv));
  iRmsMv     = sqrt(fmax(0.0, sii / AC_SAMPLES - mi * mi));
}

double readFanMv() {
  double s = 0;
  for (int k = 0; k < DC_SAMPLES; k++) {
    s += analogReadMilliVolts(ACS_FAN_PIN);
    delayMicroseconds(200);
  }
  return s / DC_SAMPLES;
}

double mvToAmps(double mv) {
  return mv / (ACS_MV_PER_A * ACS_DIVIDER_RATIO);
}

// Same JSON for both transports; the field names match the API exactly.
bool publishReading(const char* id, double volts, double amps, double watts, double wh) {
  char payload[200];
  snprintf(payload, sizeof(payload),
           "{\"device_id\":\"%s\",\"voltage_v\":%.1f,\"current_a\":%.3f,"
           "\"power_w\":%.2f,\"energy_wh\":%.4f}",
           id, volts, amps, watts, wh);

  bool ok;
  if (USE_HTTP) {
    HTTPClient http;
    String url = String("http://") + LAPTOP_IP + ":" + API_PORT + "/api/readings";
    http.begin(url);
    http.setTimeout(3000);
    http.addHeader("Content-Type", "application/json");
    http.addHeader("X-API-Key", API_KEY);
    int code = http.POST((uint8_t*)payload, strlen(payload));
    ok = (code == 200);
    Serial.printf("%s HTTP %d: %s\n", ok ? "Sent" : "SEND FAILED", code, payload);
    if (!ok && code > 0) Serial.println(http.getString());     // API's reason (401, 422...)
    if (code < 0) Serial.println("  -> laptop not reachable: check LAPTOP_IP, run_all.py --lan, firewall");
    http.end();
  } else {
    ok = mqtt.publish(MQTT_TOPIC, payload);
    Serial.print(ok ? "Published: " : "PUBLISH FAILED: ");
    Serial.println(payload);
  }
  return ok;
}

// Rough normal-distribution noise (sum of uniforms), for test data.
double noise(double sd) {
  double s = 0;
  for (int k = 0; k < 6; k++) s += random(-1000, 1001) / 1000.0;
  return s / 2.45 * sd;
}

// Test data: realistic fan + bulb readings, with a 4-reading fault every
// 150 readings (~5 min at 2 s): fan blades "blocked", bulb "surge".
void sendTestData(double hours) {
  static unsigned long n = 0;
  n++;
  bool fault = (n % 150) >= 140 && (n % 150) < 144;

  double fanV = 12.0 + noise(0.05);
  double fanA = (fault ? 1.10 : 0.38) + noise(0.02);
  double bulbV = 230.0 + noise(1.5);
  double bulbA = (fault ? 0.43 : 0.26) + noise(0.008);
  fanEnergyWh  += fanV * fanA * hours;
  bulbEnergyWh += bulbV * bulbA * hours;

  if (fault) Serial.println("TEST DATA: injecting fault");
  publishReading(FAN_ID, fanV, fanA, fanV * fanA, fanEnergyWh);
  publishReading(BULB_ID, bulbV, bulbA, bulbV * bulbA, bulbEnergyWh);
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  analogSetPinAttenuation(ZMPT_PIN, ADC_11db);
  analogSetPinAttenuation(ACS_BULB_PIN, ADC_11db);
  analogSetPinAttenuation(ACS_FAN_PIN, ADC_11db);

  Serial.printf("MODE %d: measuring %s%s%s\n", MODE,
                MEASURE_BULB ? "bulb" : "", (MEASURE_BULB && MEASURE_FAN) ? " + " : "",
                MEASURE_FAN ? "fan" : "");

  // Fan sensor zero point (fan must be OFF now).
  if (MEASURE_FAN && !USE_TEST_DATA) {
    delay(500);
    double s = 0;
    for (int k = 0; k < 2000; k++) { s += analogReadMilliVolts(ACS_FAN_PIN); delayMicroseconds(250); }
    fanZeroMv = s / 2000;
    Serial.printf("Fan ACS712 zero = %.1f mV (fan must be OFF during boot)\n", fanZeroMv);
  }

  connectWiFi();
  if (!USE_HTTP) {
    mqtt.setServer(MQTT_SERVER, MQTT_PORT);
    mqtt.setBufferSize(256);
  } else {
    Serial.printf("Sending to http://%s:%d/api/readings\n", LAPTOP_IP, API_PORT);
  }
  if (USE_TEST_DATA) Serial.println("TEST DATA mode: sensors are NOT read");
  randomSeed(esp_random());
  lastEnergyMs = millis();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) connectWiFi();
  if (!USE_HTTP) {
    if (!mqtt.connected()) connectMQTT();
    mqtt.loop();
  }

  if (millis() - lastPublishMs < PUBLISH_INTERVAL_MS) return;
  lastPublishMs = millis();

  unsigned long now = millis();
  double hours = (now - lastEnergyMs) / 3600000.0;
  lastEnergyMs = now;

  if (USE_TEST_DATA) {
    sendTestData(hours);
    return;
  }

  // ── Bulb: Vrms and Irms ────────────────────────────────────────────────
  if (MEASURE_BULB) {
  double vCounts, iRmsMv;
  readBulb(vCounts, iRmsMv);

  double vCorr = sqrt(fmax(0.0, vCounts * vCounts - ZMPT_NOISE_RMS_COUNTS * ZMPT_NOISE_RMS_COUNTS));
  double bulbV = (vCounts < ZMPT_NO_SIGNAL_COUNTS) ? 0.0 : vCorr * ZMPT_VOLTS_PER_COUNT;

  double iCorrMv = sqrt(fmax(0.0, iRmsMv * iRmsMv - BULB_NOISE_RMS_MV * BULB_NOISE_RMS_MV));
  double bulbA = mvToAmps(iCorrMv) * BULB_CURRENT_CAL;
  if (bulbA < BULB_MIN_AMPS || bulbV == 0.0) bulbA = 0.0;
  // A regular (incandescent) bulb is resistive, so power factor ~ 1 and
  // P = Vrms x Irms. (Not true for LED/CFL bulbs.)
  double bulbW = bulbV * bulbA;
  bulbEnergyWh += bulbW * hours;
  Serial.printf("bulb Vrms counts %.1f | bulb Irms raw %.1f mV\n", vCounts, iRmsMv);
  publishReading(BULB_ID, bulbV, bulbA, bulbW, bulbEnergyWh);
  }

  // ── Fan: DC current ────────────────────────────────────────────────────
  if (MEASURE_FAN) {
  double fanMv = readFanMv();
  double fanA = fabs(mvToAmps(fanMv - fanZeroMv)) * FAN_CURRENT_CAL;
  if (fanA < FAN_MIN_AMPS) fanA = 0.0;
  double fanV = FAN_SUPPLY_VOLTS;
  double fanW = fanV * fanA;
  fanEnergyWh += fanW * hours;
  Serial.printf("fan %.1f mV (zero %.1f)\n", fanMv, fanZeroMv);
  publishReading(FAN_ID, fanV, fanA, fanW, fanEnergyWh);
  }
}