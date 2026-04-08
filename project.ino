#include <IRremote.hpp>

#define IR_RECEIVE_PIN A0

const uint8_t NEXT_COMMAND = 67;
const uint8_t PREV_COMMAND = 68;

unsigned long lastActionTime = 0;
const unsigned long debounceMs = 400;

uint8_t lastCommand = 255;

void setup() {
  Serial.begin(9600);
  IrReceiver.begin(IR_RECEIVE_PIN, ENABLE_LED_FEEDBACK);
  Serial.println("IR PowerPoint remote ready");
}

void loop() {
  if (IrReceiver.decode()) {
    unsigned long now = millis();
    uint8_t cmd = IrReceiver.decodedIRData.command;
    bool isRepeat = (IrReceiver.decodedIRData.flags & IRDATA_FLAGS_IS_REPEAT);

    if (!isRepeat) {
      if ((cmd == NEXT_COMMAND || cmd == PREV_COMMAND) &&
          (now - lastActionTime > debounceMs || cmd != lastCommand)) {

        if (cmd == NEXT_COMMAND) {
          Serial.println("NEXT");
        }
        else if (cmd == PREV_COMMAND) {
          Serial.println("PREV");
        }

        lastActionTime = now;
        lastCommand = cmd;
      }
    }

    IrReceiver.resume();
  }
}