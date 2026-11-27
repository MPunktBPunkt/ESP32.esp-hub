#pragma once

/**
 * @file ExampleUptimeModule.h
 * @brief Optional demo BaseModule (enable with ESPHUB_ENABLE_EXAMPLE_MODULE).
 *
 * Base repository (keep when forking/copying):
 * https://github.com/MPunktBPunkt/ESP32.esp-hub
 */

#include "../core/BaseModule.h"
#include "../core/Fsm.h"

/**
 * @brief Example module that exposes loop-count / uptime extras in /api/status.
 *
 * Demonstrates Fsm<> for a tiny domain phase machine (Idle → Running).
 * Not registered by default — see README / M10 docs.
 */
class ExampleUptimeModule : public BaseModule {
public:
    enum class Phase : uint8_t { Idle = 0, Running = 1 };

    const char* name() const override { return "example_uptime"; }
    void begin() override;
    void loop() override;
    void appendStatusJson(String& json) override;
    bool selfTest(String& report) override;

    static const char* phaseName(Phase p);

private:
    uint32_t loops_ = 0;
    Fsm<Phase> phase_;
};
