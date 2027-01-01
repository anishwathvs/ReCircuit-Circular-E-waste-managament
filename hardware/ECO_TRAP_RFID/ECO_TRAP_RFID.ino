#include <SPI.h>
#include <MFRC522.h>
#include <WiFi.h>
#include <HTTPClient.h>

#define SS_PIN 5
#define RST_PIN 22

MFRC522 rfid(SS_PIN, RST_PIN);

// CHANGE THESE FOUR VALUES BEFORE UPLOADING

const char* ssid = "YOUR_WIFI_NAME";
const char* password = "YOUR_WIFI_PASSWORD";

const char* serverUrl =
  "http://YOUR_LAPTOP_IP:5001/api/iot/rfid/scan";

const char* apiKey = "YOUR_RFID_API_KEY";

void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);

  Serial.print("Connecting to WiFi");

  unsigned long startTime = millis();

  while (WiFi.status() != WL_CONNECTED &&
         millis() - startTime < 30000) {
    delay(500);
    Serial.print(".");
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi connected!");
    Serial.print("ESP32 IP Address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\nWiFi connection failed!");
  }
}

void sendScan(String uid) {
  if (WiFi.status() != WL_CONNECTED) {
    connectWiFi();
  }

  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("Cannot send scan: WiFi disconnected");
    return;
  }

  WiFiClient client;
  HTTPClient http;

  if (!http.begin(client, serverUrl)) {
    Serial.println("HTTP initialization failed");
    return;
  }

  http.setTimeout(15000);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("x-api-key", apiKey);

  String jsonData = "{\"uid\":\"" + uid + "\"}";

  Serial.println("Sending scan to ReCircuit...");
  Serial.println(jsonData);

  int responseCode = http.POST(jsonData);

  Serial.print("HTTP Response Code: ");
  Serial.println(responseCode);

  if (responseCode > 0) {
    Serial.println("Server Response:");
    Serial.println(http.getString());
  }

  if (responseCode == 201) {
    Serial.println("SUCCESS!");
  } else {
    Serial.println("Scan submission failed!");
  }

  http.end();
}

void setup() {
  Serial.begin(115200);
  delay(1000);

  SPI.begin(18, 19, 23, 5);
  rfid.PCD_Init();

  Serial.println("========================");
  Serial.println("ReCircuit - ECO-TRAP");
  Serial.println("========================");

  rfid.PCD_DumpVersionToSerial();

  connectWiFi();

  Serial.println("Ready! Scan your RFID tag.");
}

void loop() {
  if (!rfid.PICC_IsNewCardPresent()) {
    delay(50);
    return;
  }

  if (!rfid.PICC_ReadCardSerial()) {
    delay(50);
    return;
  }

  String uid = "";

  for (byte i = 0; i < rfid.uid.size; i++) {
    if (rfid.uid.uidByte[i] < 0x10) {
      uid += "0";
    }

    uid += String(rfid.uid.uidByte[i], HEX);
  }

  uid.toUpperCase();

  Serial.println("\nRFID TAG DETECTED!");
  Serial.print("RFID UID: ");
  Serial.println(uid);

  rfid.PICC_HaltA();
  rfid.PCD_StopCrypto1();

  sendScan(uid);

  delay(1500);
}