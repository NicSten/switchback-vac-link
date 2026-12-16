#include "link_core.h"
#include <cstdio>
int main(){
    Receiver r;
    Button b;
    bool ack=false;
    unsigned seen=0;
    puts("ms,held,loss,demand,feedback");
    for(unsigned t=0;t<DURATION_MS;t+=LOOP_MS){
        bool held=(t>=PRESS_MS&&t<RELEASE_MS)||(t>=SECOND_MS&&t<REARM_MS)||(t>=THIRD_MS&&t<FINAL_MS);
        bool loss=t>=LOSS_MS&&t<RECOVER_MS;
        Cmd cmd=b.sample(t,held);
        r.tick(t);
        if(t%POLL_MS==0){
            Frame q=r.poll(t,t);
            if(!loss){
                seen=t; ack=q.command==PollOn;
                if(cmd!=NoReply)r.accept(t,packet(q.ticket,cmd));
            }
        }
        printf("%u,%d,%d,%d,%d\n",t,held,loss,r.on,ack&&t-seen<STALE_MS);
    }
}
