#include "esphome.h"

class UartReadLineSensor : public Component, public UARTDevice, public TextSensor {
 public:
  UartReadLineSensor(UARTComponent *parent) : UARTDevice(parent) {}

  void setup() override {
    // nothing to do here
  }

  void loop() override {
    const int max_line_length = 128;
    static char buffer[max_line_length];
    static int pos = 0;

    while (available()) {
      char readch = read();
      if (readch == '\r') { // Ende der Zeile
        if (pos > 0) {
          buffer[pos] = 0;
          publish_state(buffer);
          pos = 0;
        }
      } else if (readch == '\n') {
        // Ignoriere Newlines (LF), da KACO \n am Anfang schickt
      } else {
        if (pos < max_line_length - 1) {
          buffer[pos++] = readch;
          buffer[pos] = 0;
        }
      }
    }
  }
};
