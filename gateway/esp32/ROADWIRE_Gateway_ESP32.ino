/*
  ROADWIRE Gateway for ESP32 / TWAI
  Protocol: ROADWIRE_GATEWAY 1.0
  Version: 1.0.0

  Receive-only reference gateway. The TWAI controller is always installed in
  TWAI_MODE_LISTEN_ONLY. FRAME_TX requests are rejected.

  Dependencies:
    - ESP32 Arduino core
    - Links2004 arduinoWebSockets library (WebSocketsServer)

  Hardware:
    ESP32 + external CAN transceiver.
    Change CAN_TX_PIN / CAN_RX_PIN for your board.
*/

#include <WiFi.h>
#include <WebSocketsServer.h>
#include "driver/twai.h"

static const char* AP_SSID = "ROADWIRE-GATEWAY";
static const char* AP_PASSWORD = "roadwire-local"; // change before field use
static const uint16_t WS_PORT = 8765;
static const gpio_num_t CAN_TX_PIN = GPIO_NUM_5;
static const gpio_num_t CAN_RX_PIN = GPIO_NUM_4;
static const char* GW_NAME = "ESP32 ROADWIRE Gateway";
static const char* GW_VERSION = "1.0.0";

WebSocketsServer webSocket(WS_PORT);

bool canInstalled = false;
bool canStarted = false;
uint32_t canBitrate = 500000;
String channelName = "CAN-A";
uint32_t sequenceNo = 0;
uint64_t rxFrames = 0;
uint32_t errorCount = 0;

static long jsonInt(const String& s, const char* key, long fallback) {
  String token = String("\"") + key + "\"";
  int p = s.indexOf(token);
  if (p < 0) return fallback;
  p = s.indexOf(':', p + token.length());
  if (p < 0) return fallback;
  p++;
  while (p < (int)s.length() && (s[p] == ' ' || s[p] == '\t')) p++;
  return s.substring(p).toInt();
}

static String jsonString(const String& s, const char* key, const String& fallback) {
  String token = String("\"") + key + "\"";
  int p = s.indexOf(token);
  if (p < 0) return fallback;
  p = s.indexOf(':', p + token.length());
  if (p < 0) return fallback;
  p = s.indexOf('"', p + 1);
  if (p < 0) return fallback;
  int q = s.indexOf('"', p + 1);
  if (q < 0) return fallback;
  return s.substring(p + 1, q);
}

static bool hasType(const String& s, const char* type) {
  return s.indexOf(String("\"type\":\"") + type + "\"") >= 0 ||
         s.indexOf(String("\"type\": \"") + type + "\"") >= 0;
}

static void sendText(uint8_t client, const String& text) {
  webSocket.sendTXT(client, text);
}

static void sendError(uint8_t client, const char* code, const String& message) {
  String out = "{\"type\":\"ERROR\",\"protocol\":\"ROADWIRE_GATEWAY\",\"version\":\"1.0\",\"code\":\"";
  out += code;
  out += "\",\"message\":\"";
  out += message;
  out += "\"}";
  sendText(client, out);
}

static void sendCapabilities(uint8_t client) {
  String out = "{\"type\":\"CAPABILITIES\",\"protocol\":\"ROADWIRE_GATEWAY\",\"protocol_version\":\"1.0\",\"name\":\"";
  out += GW_NAME;
  out += "\",\"gateway_version\":\"";
  out += GW_VERSION;
  out += "\",\"capabilities\":{\"classic_can\":true,\"can_fd\":false,\"listen_only\":true,\"frame_tx\":false,\"timestamping\":\"software\",\"channels\":1,\"bitrates\":[125000,250000,500000,800000,1000000]}}";
  sendText(client, out);
}

static void sendStatus(uint8_t client, const char* state) {
  String out = "{\"type\":\"STATUS\",\"protocol\":\"ROADWIRE_GATEWAY\",\"version\":\"1.0\",\"state\":\"";
  out += state;
  out += "\",\"channel\":\"" + channelName + "\",\"bitrate\":" + String(canBitrate);
  out += ",\"rx_frames\":" + String((uint32_t)rxFrames) + ",\"errors\":" + String(errorCount) + "}";
  sendText(client, out);
}

static bool timingFor(uint32_t bitrate, twai_timing_config_t& timing) {
  switch (bitrate) {
    case 125000: timing = TWAI_TIMING_CONFIG_125KBITS(); return true;
    case 250000: timing = TWAI_TIMING_CONFIG_250KBITS(); return true;
    case 500000: timing = TWAI_TIMING_CONFIG_500KBITS(); return true;
    case 800000: timing = TWAI_TIMING_CONFIG_800KBITS(); return true;
    case 1000000: timing = TWAI_TIMING_CONFIG_1MBITS(); return true;
    default: return false;
  }
}

static void stopCan() {
  if (canStarted) {
    twai_stop();
    canStarted = false;
  }
  if (canInstalled) {
    twai_driver_uninstall();
    canInstalled = false;
  }
}

static bool startCan(uint32_t bitrate) {
  stopCan();

  twai_timing_config_t timing;
  if (!timingFor(bitrate, timing)) return false;

  twai_general_config_t general = TWAI_GENERAL_CONFIG_DEFAULT(CAN_TX_PIN, CAN_RX_PIN, TWAI_MODE_LISTEN_ONLY);
  general.rx_queue_len = 100;
  general.tx_queue_len = 0;
  twai_filter_config_t filter = TWAI_FILTER_CONFIG_ACCEPT_ALL();

  if (twai_driver_install(&general, &timing, &filter) != ESP_OK) return false;
  canInstalled = true;
  if (twai_start() != ESP_OK) {
    stopCan();
    return false;
  }
  canStarted = true;
  return true;
}

static void broadcastFrame(const twai_message_t& msg) {
  String out;
  out.reserve(300);
  out = "{\"type\":\"FRAME_RX\",\"protocol\":\"ROADWIRE_GATEWAY\",\"version\":\"1.0\",\"sequence\":";
  out += String(sequenceNo++);
  out += ",\"timestamp\":" + String((double)esp_timer_get_time() / 1000.0, 3);
  out += ",\"channel\":\"" + channelName + "\",\"can_id\":" + String(msg.identifier);
  out += ",\"extended\":" + String(msg.extd ? "true" : "false");
  out += ",\"remote\":" + String(msg.rtr ? "true" : "false");
  out += ",\"fd\":false,\"bitrate_switch\":false,\"error_state_indicator\":false";
  out += ",\"dlc\":" + String(msg.data_length_code) + ",\"data\":[";
  for (int i = 0; i < msg.data_length_code; i++) {
    if (i) out += ',';
    out += String(msg.data[i]);
  }
  out += "]}";
  webSocket.broadcastTXT(out);
}

static void handleMessage(uint8_t client, const String& msg) {
  if (hasType(msg, "HELLO")) {
    sendCapabilities(client);
    return;
  }

  if (hasType(msg, "CONFIGURE")) {
    String mode = jsonString(msg, "mode", "");
    if (mode != "LISTEN_ONLY") {
      sendError(client, "LISTEN_ONLY_REQUIRED", "Only LISTEN_ONLY mode is accepted.");
      return;
    }
    long b = jsonInt(msg, "bitrate", 500000);
    twai_timing_config_t test;
    if (!timingFor((uint32_t)b, test)) {
      sendError(client, "UNSUPPORTED_BITRATE", "Unsupported classic CAN bitrate.");
      return;
    }
    canBitrate = (uint32_t)b;
    channelName = jsonString(msg, "channel", "CAN-A");
    sendStatus(client, "CONFIGURED");
    return;
  }

  if (hasType(msg, "START")) {
    String mode = jsonString(msg, "mode", "");
    if (mode != "LISTEN_ONLY") {
      sendError(client, "LISTEN_ONLY_REQUIRED", "START requires LISTEN_ONLY mode.");
      return;
    }
    if (!startCan(canBitrate)) {
      errorCount++;
      sendError(client, "CAN_INIT_FAILED", "TWAI listen-only initialization failed.");
      return;
    }
    sendStatus(client, "LISTENING");
    return;
  }

  if (hasType(msg, "STOP")) {
    stopCan();
    sendStatus(client, "STOPPED");
    return;
  }

  if (hasType(msg, "PING")) {
    long sentAt = jsonInt(msg, "sent_at", 0);
    String out = "{\"type\":\"PONG\",\"protocol\":\"ROADWIRE_GATEWAY\",\"version\":\"1.0\",\"sent_at\":" + String(sentAt) + "}";
    sendText(client, out);
    return;
  }

  if (hasType(msg, "FRAME_TX")) {
    sendError(client, "TX_LOCKED", "FRAME_TX is disabled by this ROADWIRE Gateway build.");
    return;
  }

  sendError(client, "BAD_REQUEST", "Unsupported ROADWIRE Gateway message.");
}

static void onWebSocketEvent(uint8_t client, WStype_t type, uint8_t* payload, size_t length) {
  if (type == WStype_TEXT) {
    handleMessage(client, String((char*)payload, length));
  }
}

void setup() {
  Serial.begin(115200);
  WiFi.mode(WIFI_AP);
  WiFi.softAP(AP_SSID, AP_PASSWORD);
  Serial.print("ROADWIRE Gateway AP: ");
  Serial.println(WiFi.softAPIP());
  Serial.printf("WebSocket: ws://%s:%u\n", WiFi.softAPIP().toString().c_str(), WS_PORT);

  webSocket.begin();
  webSocket.onEvent(onWebSocketEvent);
}

void loop() {
  webSocket.loop();

  if (canStarted) {
    twai_message_t msg;
    while (twai_receive(&msg, 0) == ESP_OK) {
      rxFrames++;
      broadcastFrame(msg);
    }
  }

  delay(1);
}
