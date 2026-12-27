#include <WiFi.h>
#include <PubSubClient.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <math.h>

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

const char* ssid = "Wokwi-GUEST";
const char* password = "";
const char* mqtt_server = "broker.hivemq.com";
const int mqtt_port = 1883;
const char* mqtt_topic = "suruvishal/leo/telemetry";

WiFiClient espClient;
PubSubClient client(espClient);

const float EARTH_RADIUS_KM = 6371.0;
const float SAT_ALTITUDE_KM = 550.0;
const float FREQ_GHZ = 12.0;
const float SPEED_OF_LIGHT = 299792.458;
const float SAT_VELOCITY_KMS = 7.59;
const float MIN_ELEVATION_DEG = 10.0;

struct Satellite {
  const char* name;
  float elevationDeg;
  bool rising;
  float slantRangeKm;
  float fsplDb;
  float dopplerKHz;
  float snrDb;
  String status;
};

Satellite sats[2] = {
  {"SAT-1", 40.0, true, 0, 0, 0, 0, "LOS"},
  {"SAT-2", 5.0,  true, 0, 0, 0, 0, "LOS"}
};

int activeSatIndex = 0;
unsigned long lastUpdate = 0;

void connectWiFi() {
  Serial.print("Connecting to WiFi");
  WiFi.begin(ssid, password, 6);
  while (WiFi.status() != WL_CONNECTED) {
    delay(250);
    Serial.print(".");
  }
  Serial.println(" Connected!");
}

void reconnectMQTT() {
  while (!client.connected()) {
    Serial.print("Connecting to MQTT...");
    String clientId = "ESP32_LEO_" + String(random(0xffff), HEX);
    if (client.connect(clientId.c_str())) {
      Serial.println(" connected!");
    } else {
      Serial.print(" failed, rc=");
      Serial.print(client.state());
      delay(2000);
    }
  }
}

void updateSatellite(Satellite &sat, float step) {
  if (sat.rising) {
    sat.elevationDeg += step;
    if (sat.elevationDeg >= 85.0) sat.rising = false;
  } else {
    sat.elevationDeg -= step;
    if (sat.elevationDeg <= 0.0) {
      sat.elevationDeg = 0.0;
      sat.rising = true;
    }
  }

  float elRad = sat.elevationDeg * PI / 180.0;
  float r = EARTH_RADIUS_KM;
  float h = SAT_ALTITUDE_KM;
  sat.slantRangeKm = sqrt(pow(r * sin(elRad), 2) + 2 * r * h + pow(h, 2)) - r * sin(elRad);
  sat.fsplDb = 92.45 + 20.0 * log10(sat.slantRangeKm) + 20.0 * log10(FREQ_GHZ);
  sat.dopplerKHz = -(SAT_VELOCITY_KMS * cos(elRad) * (sat.rising ? 1.0 : -1.0)) * (FREQ_GHZ * 1e6) / SPEED_OF_LIGHT;
  sat.snrDb = (65.0 - sat.fsplDb + 30.0) - (-105.0);

  if (sat.elevationDeg < MIN_ELEVATION_DEG) sat.status = "LOS";
  else if (sat.snrDb > 12.0) sat.status = "LOCKED";
  else sat.status = "ACQ";
}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("SSD1306 allocation failed!");
    for (;;);
  }

  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 20);
  display.println("Connecting WiFi/MQTT");
  display.display();

  connectWiFi();
  client.setServer(mqtt_server, mqtt_port);
}

void loop() {
  if (!client.connected()) reconnectMQTT();
  client.loop();

  if (millis() - lastUpdate < 1000) return;
  lastUpdate = millis();

  updateSatellite(sats[0], 1.5);
  updateSatellite(sats[1], 1.8);

  String handoverFlag = "NO";
  int otherIdx = 1 - activeSatIndex;
  if (sats[activeSatIndex].elevationDeg < MIN_ELEVATION_DEG && sats[otherIdx].elevationDeg >= MIN_ELEVATION_DEG) {
    activeSatIndex = otherIdx;
    handoverFlag = "YES";
  }

  Satellite &act = sats[activeSatIndex];

  char payload[200];
  snprintf(payload, sizeof(payload),
    "{\"sat\":\"%s\",\"el\":%.2f,\"rng\":%.1f,\"fspl\":%.2f,\"dopp\":%.2f,\"snr\":%.2f,\"status\":\"%s\",\"handover\":\"%s\"}",
    act.name, act.elevationDeg, act.slantRangeKm, act.fsplDb, act.dopplerKHz, act.snrDb, act.status.c_str(), handoverFlag.c_str());

  client.publish(mqtt_topic, payload);
  Serial.print("PUB -> ");
  Serial.println(payload);

  display.clearDisplay();
  display.setCursor(0, 0);
  display.printf("%s [%s] MQTT\n", act.name, act.status.c_str());
  display.drawLine(0, 9, 128, 9, SSD1306_WHITE);
  display.setCursor(0, 14);
  display.printf("Elev : %.1f deg\n", act.elevationDeg);
  display.printf("Range: %.0f km\n", act.slantRangeKm);
  display.printf("Dopp : %+.1f kHz\n", act.dopplerKHz);
  display.printf("SNR  : %.1f dB\n", act.snrDb);
  display.display();
}