/*
 * ic_sense_node.ino — nó sensor IC Sensing para ESP-12 (ESP8266)
 * Invisible Cartographies · Buinho FabLab · CC-BY-SA 4.0
 *
 * Um nó por sala. Lê os sensores e faz POST JSON à plataforma a cada 30 s.
 *
 * HARDWARE (nota importante: o ESP-12 só tem UM pin analógico, A0 —
 * por isso o microfone fica no A0 e o resto é digital via I2C):
 *   A0        → microfone com amplificador (MAX9814 ou MAX4466) — nível sonoro
 *   D1 (SCL) / D2 (SDA) → barramento I2C partilhado:
 *       BH1750  — luminosidade (lux)
 *       SCD41   — CO2 (proxy de ocupação) + temperatura + humidade
 *
 * BIBLIOTECAS (Arduino Library Manager):
 *   - BH1750 (Christopher Laws)
 *   - Sensirion I2C SCD4x
 *   - ESP8266WiFi / ESP8266HTTPClient (core ESP8266)
 *
 * CONFIGURAR ABAIXO: WiFi, URL da plataforma e o token da sala
 * (gerado com `python manage.py add-room "Nome da Sala"`).
 */

#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <WiFiClientSecure.h>
#include <Wire.h>
#include <BH1750.h>
#include <SensirionI2CScd4x.h>

// ---------------------------------------------------------------- CONFIG
const char* WIFI_SSID  = "MUSEU_WIFI";
const char* WIFI_PASS  = "password";
const char* INGEST_URL = "https://ic-sensing.onrender.com/api/v1/ingest";
const char* ROOM_TOKEN = "COLAR_TOKEN_DA_SALA_AQUI";
const unsigned long INTERVAL_MS = 30000;  // 30 s entre envios

// Calibração do microfone: ajustar no local com um sonómetro de referência
// (app de telemóvel serve para começar). dB = OFFSET + SLOPE * log10(pico-a-pico)
const float MIC_DB_OFFSET = 18.0;
const float MIC_DB_SLOPE  = 14.0;

// ---------------------------------------------------------------- estado
BH1750 lightMeter;
SensirionI2CScd4x scd4x;
unsigned long lastPost = 0;

void setup() {
  Serial.begin(115200);
  Wire.begin(4, 5);  // SDA=GPIO4 (D2), SCL=GPIO5 (D1)

  lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);

  scd4x.begin(Wire);
  scd4x.stopPeriodicMeasurement();  // reset de estado após reboot
  scd4x.startPeriodicMeasurement(); // 1.ª leitura válida após ~5 s

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("WiFi");
  while (WiFi.status() != WL_CONNECTED) { delay(500); Serial.print("."); }
  Serial.println(" OK " + WiFi.localIP().toString());
}

// Nível sonoro: amostra o A0 durante 500 ms e converte o pico-a-pico
// numa estimativa de dB. Não é um sonómetro certificado — é um indicador
// relativo consistente, que é o que o semáforo sensorial precisa.
float readNoiseDb() {
  unsigned long t0 = millis();
  int vMin = 1024, vMax = 0;
  while (millis() - t0 < 500) {
    int v = analogRead(A0);
    if (v < vMin) vMin = v;
    if (v > vMax) vMax = v;
  }
  int peakToPeak = vMax - vMin;
  if (peakToPeak < 1) peakToPeak = 1;
  return MIC_DB_OFFSET + MIC_DB_SLOPE * log10((float)peakToPeak);
}

void loop() {
  if (millis() - lastPost < INTERVAL_MS) { delay(50); return; }
  lastPost = millis();

  // --- ler sensores
  float noiseDb = readNoiseDb();
  float lux = lightMeter.readLightLevel();

  uint16_t co2 = 0;
  float temp = 0, rh = 0;
  bool scdOk = (scd4x.readMeasurement(co2, temp, rh) == 0) && co2 > 0;

  // --- montar JSON (só métricas com leitura válida)
  String json = "{\"token\":\"" + String(ROOM_TOKEN) + "\",\"readings\":{";
  json += "\"noise_db\":" + String(noiseDb, 1);
  if (lux >= 0) json += ",\"lux\":" + String(lux, 0);
  if (scdOk) {
    json += ",\"co2_ppm\":" + String(co2);
    json += ",\"temp_c\":" + String(temp, 1);
    json += ",\"rh_pct\":" + String(rh, 1);
  }
  json += "}}";

  // --- enviar
  if (WiFi.status() == WL_CONNECTED) {
    WiFiClientSecure client;
    client.setInsecure();  // aceitável aqui: dados públicos, auth por token
    HTTPClient http;
    http.begin(client, INGEST_URL);
    http.addHeader("Content-Type", "application/json");
    int code = http.POST(json);
    Serial.printf("POST %d — %s\n", code, json.c_str());
    http.end();
  } else {
    Serial.println("WiFi caiu, a religar...");
    WiFi.reconnect();
  }
}
