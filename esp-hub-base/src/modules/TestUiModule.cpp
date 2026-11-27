/**
 * @file TestUiModule.cpp
 * @brief TestUiModule panel/API bodies — empty when ESPHUB_ENABLE_TEST_MODULE=0.
 */

#include "../core/EspHubConfig.h"

#if ESPHUB_ENABLE_TEST_MODULE

#include "TestUiModule.h"

static const char PANEL_HTML[] PROGMEM =
    "<div class=\"card\"><h3>Test Module</h3>"
    "<table><tr><td>Ping</td><td id=\"test-ping\">-</td></tr>"
    "<tr><td>Ticks</td><td id=\"test-ticks\">-</td></tr></table>"
    "<div class=\"btnrow\"><button type=\"button\" class=\"btn row\" id=\"test-btn\">Ping API</button></div>"
    "<div class=\"msg\" id=\"test-msg\"></div></div>";

static const char PANEL_JS[] PROGMEM =
    "(function(){"
    "window.__esphubTabHooks=window.__esphubTabHooks||{};"
    "window.__esphubTabHooks.test={"
    "onStatus:function(s){"
    "var el=document.getElementById('test-ticks');"
    "if(el) el.textContent=(s.testTicks!=null)?s.testTicks:'-';"
    "}"
    "};"
    "var b=document.getElementById('test-btn');"
    "if(b) b.onclick=function(){"
    "fetch('/api/test/ping').then(function(r){return r.json();}).then(function(j){"
    "var p=document.getElementById('test-ping'); if(p) p.textContent=j.ok?'ok':'fail';"
    "var m=document.getElementById('test-msg'); if(m) m.textContent=JSON.stringify(j);"
    "}).catch(function(){});"
    "};"
    "})();";

void TestUiModule::handlePanel() {
    if (!server_) return;
    WebSend::htmlP(*server_, PANEL_HTML);
}

void TestUiModule::handleScript() {
    if (!server_) return;
    WebSend::jsP(*server_, PANEL_JS);
}

void TestUiModule::handlePing() {
    if (!server_) return;
    String j = "{\"ok\":true,\"module\":\"test_ui\",\"ticks\":";
    j += String(ticks_);
    j += "}";
    server_->sendHeader(F("Access-Control-Allow-Origin"), F("*"));
    server_->send(200, F("application/json"), j);
}

#endif  // ESPHUB_ENABLE_TEST_MODULE
