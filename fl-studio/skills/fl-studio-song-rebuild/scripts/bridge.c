#include <CoreMIDI/CoreMIDI.h>
#include <stdio.h>
#include <unistd.h>
#include <signal.h>
static volatile sig_atomic_t ping;
static void request(int n){ping=1;}
static void receive(const MIDIPacketList *list,void *context,void *src){
 const MIDIPacket *p=&list->packet[0];
 for(unsigned i=0;i<list->numPackets;i++,p=MIDIPacketNext(p))
 if(p->length==3 && p->data[0]==0xbf && p->data[1]==119)
 printf("FL Studio replied: %u\n",p->data[2]);
}
int main(){
 setbuf(stdout,NULL);
 MIDIClientRef c; MIDIEndpointRef src,dst;
 if(MIDIClientCreate(CFSTR("Song Rebuild"),NULL,NULL,&c)||
 MIDISourceCreate(c,CFSTR("Rebuild In"),&src)||
 MIDIDestinationCreate(c,CFSTR("Rebuild Out"),receive,NULL,&dst))return 1;
 MIDIObjectSetIntegerProperty(src,kMIDIPropertyUniqueID,0x52656231);
 MIDIObjectSetIntegerProperty(dst,kMIDIPropertyUniqueID,0x52656232);
 signal(SIGUSR1,request);
 printf("Ready PID %d\n",getpid());
 for(;;){
 CFRunLoopRunInMode(kCFRunLoopDefaultMode,0.1,false);
 if(ping){ping=0;MIDIPacketList l; Byte b[]={0xbf,118,42};
 MIDIPacketListAdd(&l,sizeof(l),MIDIPacketListInit(&l),0,3,b);
 printf("Ping status %d\n",(int)MIDIReceived(src,&l));}
 }}
