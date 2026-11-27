/**
 * @file ExampleUptimeModule.cpp
 * @brief ExampleUptimeModule implementation.
 *
 * Base repository (keep when forking/copying):
 * https://github.com/MPunktBPunkt/ESP32.esp-hub
 */

#include "ExampleUptimeModule.h"

const char* ExampleUptimeModule::phaseName(Phase p) {
    switch (p) {
        case Phase::Idle: return "idle";
        case Phase::Running: return "running";
        default: return "unknown";
    }
}

void ExampleUptimeModule::begin() {
    loops_ = 0;
    phase_.begin(Phase::Idle);
}

void ExampleUptimeModule::loop() {
    loops_++;
    if (phase_.state == Phase::Idle) {
        phase_.set(Phase::Running, phaseName, "EX");
    }
}

void ExampleUptimeModule::appendStatusJson(String& json) {
    json += ",\"exampleLoops\":";
    json += String(loops_);
    json += ",\"exampleUptimeMs\":";
    json += String((uint32_t)millis());
    json += ",\"examplePhase\":\"";
    json += phaseName(phase_.state);
    json += "\",\"examplePhaseAgeMs\":";
    json += String(phase_.ageMs());
}

bool ExampleUptimeModule::selfTest(String& report) {
    report = loops_ > 0 ? "ok" : "no_loops_yet";
    return true;
}
