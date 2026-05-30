#include <WiFi.h>
#include <WebServer.h>
#include <DHT.h>

// AERONODE creates its own network! No campus Wi-Fi needed.
const char* ap_ssid     = "AERONODE_Net";
const char* ap_password = "12345678"; // Connect your laptop to this!

#define DHTPIN       4
#define DHTTYPE      DHT22
DHT dht(DHTPIN, DHTTYPE);

const int fanPin        = 19;
const int pwmFreq       = 25; // 25Hz allows IRFZ44N to switch safely without a gate driver
const int pwmResolution = 8;

int   currentFanSpeed  = 0;
float globalTemp       = 28.5;
float globalHum        = 60.0;

unsigned long previousDhtMillis = 0;
const long    dhtInterval       = 2500;
unsigned long bootMillis        = 0;

WebServer server(80);

void addCORSHeaders() {
  server.sendHeader("Access-Control-Allow-Origin", "*");
  server.sendHeader("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
  server.sendHeader("Access-Control-Allow-Headers", "*");
}

void setup() {
  Serial.begin(115200);
  bootMillis = millis();
  dht.begin();

  ledcAttach(fanPin, pwmFreq, pwmResolution);
  ledcWrite(fanPin, 255); // 255 = Fan OFF

  Serial.println("\n=== AERONODE SYSTEM BOOT ===");
  Serial.println("Starting Local Access Point...");
  
  WiFi.mode(WIFI_AP);
  WiFi.softAP(ap_ssid, ap_password);
  
  Serial.print("AERONODE AP Started. IP address: ");
  Serial.println(WiFi.softAPIP()); // Will default to 192.168.4.1

  server.on("/status", HTTP_GET, handleStatus);
  server.on("/setSpeed", HTTP_GET, handleSetSpeed);
  server.on("/status", HTTP_OPTIONS, handlePreflight);
  server.on("/setSpeed", HTTP_OPTIONS, handlePreflight);
  
  server.begin();
}

void loop() {
  server.handleClient();

  unsigned long now = millis();
  if (now - previousDhtMillis >= dhtInterval) {
    previousDhtMillis = now;
    float t = dht.readTemperature();
    float h = dht.readHumidity();
    if (!isnan(t) && !isnan(h)) {
      globalTemp = t;
      globalHum  = h;
    }
  }
}

void handlePreflight() {
  addCORSHeaders();
  server.send(204);
}

void handleStatus() {
  addCORSHeaders();
  unsigned long uptimeMin = (millis() - bootMillis) / 60000UL;
  uint32_t freeHeap = ESP.getFreeHeap();

  // Prevents memory leaks by using a single buffer
  char json[256];
  snprintf(json, sizeof(json), 
    "{\"temp\":%.1f,\"hum\":%.1f,\"fan_speed\":%d,\"wifiSignal\":\"-45 dBm\",\"ram\":\"%lu KB free\",\"uptimeMinutes\":%lu}",
    globalTemp, globalHum, currentFanSpeed, (unsigned long)(freeHeap / 1024), uptimeMin);

  server.send(200, "application/json", json);
}

void handleSetSpeed() {
  addCORSHeaders();
  if (!server.hasArg("value")) {
    server.send(400, "text/plain", "Error");
    return;
  }
  int spd = server.arg("value").toInt();
  spd = constrain(spd, 0, 100);
  currentFanSpeed = spd;

  // Inverted PWM logic
  int duty = map(spd, 0, 100, 0, 255);
  ledcWrite(fanPin, 255 - duty); 
  
  char response[64];
  snprintf(response, sizeof(response), "{\"ok\":true,\"speed\":%d}", spd);
  server.send(200, "application/json", response);
}