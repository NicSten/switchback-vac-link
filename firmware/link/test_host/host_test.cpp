#include <cassert>
#include "link_core.h"
int main(){
    assert(selfTest());
    Button b;
    assert(b.sample(0,true)==Inhibit && b.sample(50,true)==Inhibit);
    b.sample(60,false);
    assert(b.sample(90,false)==Off);
    assert(b.sample(100,true)==NoReply);
    assert(b.sample(105,false)==Off);
    b.sample(110,true);
    assert(b.sample(140,true)==On);
    Receiver r;
    r.tick(110,true);
    r.poll(120,1);
    assert(b.sample(141,true)==On);
    assert(r.accept(141,packet(1,On)) && !r.on);
    auto reply=[&](unsigned t,Cmd c){
        r.poll(t,t);
        assert(r.accept(t,packet(t,c)));
    };
    reply(0,On);assert(!r.on);
    reply(100,Off);reply(200,On);assert(r.on);
    assert(!r.accept(201,packet(200,Off)));
    r.poll(300,123);
    assert(!r.accept(301,packet(124,On)));
    Frame bad=packet(123,On);bad.tag[0]=0;
    assert(!r.accept(302,bad));
    assert(!r.accept(400,packet(123,On)));
    r.tick(699);assert(r.on);
    r.tick(700);reply(800,On);assert(!r.on);
    reply(900,Off);reply(1000,On);
    r.tick(1001,true);reply(1100,On);assert(!r.on);
    reply(1200,Off);reply(1300,On);reply(1400,Inhibit);assert(!r.on);
    reply(UINT32_MAX-200,Off);reply(UINT32_MAX-100,On);
    r.tick(398);assert(r.on);r.tick(399);assert(!r.on);
}
