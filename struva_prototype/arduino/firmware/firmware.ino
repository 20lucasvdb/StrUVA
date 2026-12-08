
// StrUvA - Arduino Nano 33 IoT, USB serial protocol v1
#include <Arduino_LSM6DS3.h>

bool measuring = false;
bool imu_ok = false;

char command[32];
uint8_t command_length = 0;

unsigned long interval_us = 20000;
unsigned long last_measurement = 0;

void setup() {
    Serial.begin(115200);
    imu_ok = IMU.begin();
}

void handleCommand() {
    command[command_length] = '\0';

    if (strcmp(command, "*IDN?") == 0) {
        Serial.println("ID,StrUvA Nano 33 IoT,1.0");
    }

    // Set measurement interval
    else if (strncmp(command, "INTERVAL ", 9) == 0) {

        long interval_ms = atol(command + 9);

        if (interval_ms >= 10 && interval_ms <= 100) {
            interval_us = interval_ms * 1000UL;
            Serial.println("OK,INTERVAL");
        }
        else {
            Serial.println("ERR,Invalid interval");
        }
    }

    else if (strcmp(command, "START") == 0) {
        if (imu_ok) {
            measuring = true;
            last_measurement = micros();
            Serial.println("OK,START");
        }
        else {
            Serial.println("ERR,IMU initialization failed");
        }
    }

    else if (strcmp(command, "STOP") == 0) {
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

    if (!Serial) {
        measuring = false;
        return;
    }

    if (!measuring) return;

    // Check whether the measurement interval has passed
    if (micros() - last_measurement < interval_us) {
        return;
    }

    float ax, ay, az, wx, wy, wz;

    if (IMU.accelerationAvailable() && IMU.gyroscopeAvailable()) {

        unsigned long t = micros();

        if (!IMU.readAcceleration(ax, ay, az)) return;
        if (!IMU.readGyroscope(wx, wy, wz)) return;

        // Update the timestamp of the last measurement
        last_measurement = t;

        Serial.print(t);       Serial.print(',');
        Serial.print(ax, 6);   Serial.print(',');
        Serial.print(ay, 6);   Serial.print(',');
        Serial.print(az, 6);   Serial.print(',');
        Serial.print(wx, 6);   Serial.print(',');
        Serial.print(wy, 6);   Serial.print(',');
        Serial.println(wz, 6);
    }
}
