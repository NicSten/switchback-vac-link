#pragma once
#include <stdint.h>
#include "settings.h"
enum Cmd : uint8_t { Off, On, Inhibit, PollOff, PollOn, NoReply };
struct Frame {
    uint32_t ticket;
    Cmd command;
    uint8_t tag[3];
    bool valid() const {return tag[0]=='S' && tag[1]=='B' && tag[2]==1;}
};
static_assert(sizeof(Frame)==FRAME_BYTES,"wire layout");
inline Frame packet(uint32_t id,Cmd c){return {id,c,{'S','B',1}};}
// esp_wifi_set_max_tx_power takes 0.25 dBm units and ESP-IDF 4.4 keeps only these levels,
// rounding any other request down to the level below (esp_wifi.h, IDF v4.4.7). radio.tx_dbm in
// params.yaml must be one of them so the link budget and the radio agree.
constexpr bool txLevelExact(int quarter_dbm){
    return quarter_dbm==8||quarter_dbm==20||quarter_dbm==28||quarter_dbm==34||quarter_dbm==44||
           quarter_dbm==52||quarter_dbm==56||quarter_dbm==60||quarter_dbm==66||quarter_dbm==72||
           quarter_dbm==80;
}
constexpr int TX_QUARTER_DBM=int(TX_DBM)*4;
static_assert(txLevelExact(TX_QUARTER_DBM),"radio.tx_dbm is not a level the ESP32 stores exactly");
struct Button {
    uint32_t changed=0;
    bool raw=false, down=false, ready=false;
    Cmd sample(uint32_t t,bool value){
        if(raw!=value){raw=value;changed=t;}
        if(t-changed>=DEBOUNCE_MS){down=raw;if(!down)ready=true;}
        // A pending press cannot prove release after an inhibit.
        if(ready && raw && !down)return NoReply;
        return !ready?Inhibit:down?On:Off;
    }
};
struct Receiver {
    bool armed=false,on=false,pending=false;
    uint32_t issued=0,id=0,last=0;
    void reset(){armed=on=pending=false;}
    void tick(uint32_t t,bool stop=false){
        if(stop || (armed && t-last>=TIMEOUT_MS)) reset();
    }
    Frame poll(uint32_t t,uint32_t nonce){
        issued=t; id=nonce; pending=true;
        return packet(id,on?PollOn:PollOff);
    }
    bool accept(uint32_t t,Frame f){
        tick(t);
        if(!pending || !f.valid() || f.ticket!=id || t-issued>=POLL_MS || f.command>Inhibit)return false;
        pending=false;
        last=t;
        if(f.command==Inhibit)reset();
        else {
            if(f.command==Off)armed=true;
            on=armed && f.command==On;
        }
        return true;
    }
};
inline bool selfTest(){
    Receiver r;
    r.poll(0,1);r.accept(0,packet(1,Off));
    r.poll(POLL_MS,2);r.accept(POLL_MS,packet(2,On));
    if(!r.on)return false;
    r.tick(POLL_MS+TIMEOUT_MS);
    return !r.on && !r.armed;
}
