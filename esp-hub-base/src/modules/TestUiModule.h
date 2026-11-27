#pragma once

/**
 * @file TestUiModule.h
 * @brief Minimal optional module to validate UiTab + route registration (D-022).
 *
 * Enable with -DESPHUB_ENABLE_TEST_MODULE=1 (or #define before ProjectConfig).
 * Not linked when the define is 0 — sketch must not reference this TU.
 */

#include "../core/BaseModule.h"
#include "../core/WebSend.h"

class TestUiModule : public BaseModule {
public:
    const char* name() const override { return "test_ui"; }

    bool uiTab(UiTab& out) const override {
        out.id = "test";
        out.title = "Test";
        out.order = 50;
        return true;
    }

    void appendStatusJson(String& json) override {
        json += ",\"testUi\":true,\"testTicks\":";
        json += String(ticks_);
    }

    void loop() override { ticks_++; }

    void registerRoutes(WebServer& server) override {
        server.on("/ui/tab/test", HTTP_GET, [this]() { handlePanel(); });
        server.on("/ui/tab/test.js", HTTP_GET, [this]() { handleScript(); });
        server.on("/api/test/ping", HTTP_GET, [this]() { handlePing(); });
        server_ = &server;
    }

private:
    void handlePanel();
    void handleScript();
    void handlePing();

    WebServer* server_ = nullptr;
    uint32_t ticks_ = 0;
};
