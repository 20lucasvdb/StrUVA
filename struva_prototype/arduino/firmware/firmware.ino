// StrUvA - Arduino Nano 33 IoT, USB serial protocol v1
#include <Arduino_LSM6DS3.h>

bool measuring = false;
bool imu_ok = false;
char command[32];
uint8_t command_length = 0;

void setup() {
  Serial.begin(115200);
  imu_ok = IMU.begin();
}

void handleCommand() {
  command[command_length] = '\0';
  if (strcmp(command, "*IDN?") == 0) {
    Serial.println("ID,StrUvA Nano 33 IoT,1.0");
  } else if (strcmp(command, "START") == 0) {
    if (imu_ok) {
      measuring = true;
      Serial.println("OK,START");
    } else {
      Serial.println("ERR,IMU initialization failed");
    }
  } else if (strcmp(command, "STOP") == 0) {
    measuring = false;
    Serial.println("OK,STOP");
  }
  command_length = 0;
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') handleCommand();
    else if (c != '\r' && command_length < sizeof(command) - 1)
      command[command_length++] = c;
  }
  if (!Serial) { measuring = false; return; }
  if (!measuring) return;

  float ax, ay, az, wx, wy, wz;
  if (IMU.accelerationAvailable() && IMU.gyroscopeAvailable()) {
    unsigned long t = micros();
    if (!IMU.readAcceleration(ax, ay, az)) return;
    if (!IMU.readGyroscope(wx, wy, wz)) return;
    Serial.print(t);       Serial.print(',');
    Serial.print(ax, 6);   Serial.print(',');
    Serial.print(ay, 6);   Serial.print(',');
    Serial.print(az, 6);   Serial.print(',');
    Serial.print(wx, 6);   Serial.print(',');
    Serial.print(wy, 6);   Serial.print(',');
    Serial.println(wz, 6);
  }
}
