#include <Arduino.h>
#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include "../pins.h"
#include "link_core.h"
static_assert(RUN_BUTTON==BUTTON && DEMAND_LED==LED_BUILTIN,"Wrong variant");
#ifndef PEER_MAC
#define PEER_MAC 0,0,0,0,0,0
#endif
uint8_t peer[]={PEER_MAC};
static_assert(sizeof(peer)==6,"Expected six MAC octets");
QueueHandle_t inbox;
Receiver rx;
Button button;
bool active=false,reported=false;
uint32_t seen=0, sent=0, logTime=0;
void receive(const uint8_t *mac,const uint8_t *data,int len){
    if(len!=sizeof(Frame)||memcmp(mac,peer,6))return;
    Frame f;
    memcpy(&f,data,sizeof f);
    if(f.valid())xQueueOverwrite(inbox,&f);
}
void sendFrame(Frame f){
    esp_now_send(peer,reinterpret_cast<uint8_t*>(&f),sizeof f);
}
struct Result { uint32_t us; bool ok; };
QueueHandle_t results;
void benchmark(void*){
    uint32_t start=micros();
    volatile bool ok=true;
    for(int i=0;i<1000;i++){
        Receiver test;
        uint32_t nonce=esp_random();
        test.poll(0,nonce);
        ok=ok && test.accept(1,packet(nonce,Off)) && test.armed;
    }
    Result r{micros()-start,ok};
    xQueueSend(results,&r,portMAX_DELAY);
    vTaskDelete(nullptr);
}
bool measure(int cores){
    uint32_t start=micros();
    for(int i=0;i<cores;i++)
        if(xTaskCreatePinnedToCore(benchmark,"bench",3072,nullptr,1,nullptr,1-i)!=pdPASS)return false;
    for(int i=0;i<cores;i++){
        Result r;
        if(!xQueueReceive(results,&r,pdMS_TO_TICKS(2000))||!r.ok)return false;
        Serial.printf("worker %u us\n",r.us);
    }
    Serial.printf("%d cores total %u us\n",cores,micros()-start);
    return true;
}
void setup(){
    pinMode(DEMAND_LED,OUTPUT);
    digitalWrite(DEMAND_LED,LOW);
    pinMode(RUN_BUTTON,INPUT);
    Serial.begin(SERIAL_BPS);
    WiFi.mode(WIFI_STA);
    WiFi.setSleep(false);
    Serial.println(WiFi.macAddress());
    inbox=xQueueCreate(1,sizeof(Frame));
    results=xQueueCreate(2,sizeof(Result));
    if(!results||!inbox||!measure(1)||!measure(2)||!selfTest())return;
    const uint8_t blank[6]={};
    if(!memcmp(peer,blank,6)||peer[0]&1)return;
    // Transmit at the radio.tx_dbm the link budget assumes, not the ~20 dBm default.
    // Must follow esp_wifi_start, which WiFi.mode() has run. Stay inactive if it doesn't stick.
    int8_t tx=0;
    if(esp_wifi_set_max_tx_power(TX_QUARTER_DBM)!=ESP_OK ||
       esp_wifi_get_max_tx_power(&tx)!=ESP_OK || tx!=TX_QUARTER_DBM)return;
    Serial.printf("TX power %d.%02d dBm\n",tx/4,(tx%4)*25);
    if(esp_wifi_set_channel(CHANNEL,WIFI_SECOND_CHAN_NONE)!=ESP_OK ||
       esp_now_init()!=ESP_OK || esp_now_register_recv_cb(receive)!=ESP_OK)return;
    esp_now_peer_info_t info{};
    memcpy(info.peer_addr,peer,6);
    info.channel=CHANNEL;
    active=esp_now_add_peer(&info)==ESP_OK;
}
void loop(){
    uint32_t now=millis();
    bool pressed=digitalRead(RUN_BUTTON)==LOW;
    Frame f;
    if(active && RECEIVER){
        rx.tick(now,pressed);
        if(!pressed){
            if(xQueueReceive(inbox,&f,0))rx.accept(now,f);
            if(now-sent>=POLL_MS){
                sent=now;
                sendFrame(rx.poll(now,esp_random()));
            }
        }
    }else if(active){
        Cmd cmd=button.sample(now,pressed);
        if(xQueueReceive(inbox,&f,0)&&(f.command==PollOn||f.command==PollOff)){
            reported=f.command==PollOn;
            seen=now;
            if(cmd!=NoReply)sendFrame(packet(f.ticket,cmd));
        }
    }
    if(now-seen>=STALE_MS)reported=false;
    bool led=active && (RECEIVER?rx.on:(reported && now-seen<STALE_MS));
    digitalWrite(DEMAND_LED,led);
    if(now-logTime>=1000){
        logTime=now;
        uint32_t start=micros();
        bool ok=selfTest();
        Serial.printf("%s active=%d LED=%d test=%s %u us\n",RECEIVER?"RX":"TX",active,led,ok?"PASS":"FAIL",micros()-start);
    }
    delay(LOOP_MS);
}
