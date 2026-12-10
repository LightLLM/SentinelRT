/**
 * QNX native IPC: ChannelCreate / ConnectAttach / MsgSend / MsgReceive / MsgReply
 * Host builds use a loopback stub so the same protocol can be unit-tested.
 */
#include "sentinel_rt.h"
#include <stdio.h>
#include <string.h>

#ifdef __QNX__
#include <sys/neutrino.h>
#include <sys/netmgr.h>
#include <errno.h>

int srt_ipc_server_init(int *chid_out) {
    int chid = ChannelCreate(0);
    if (chid == -1) return -1;
    *chid_out = chid;
    return 0;
}

int srt_ipc_client_attach(int *coid_out) {
    /* Same-process attach for demo; multi-process would publish channel via name */
    int chid = ChannelCreate(0);
    if (chid == -1) return -1;
    int coid = ConnectAttach(ND_LOCAL_NODE, 0, chid, _NTO_SIDE_CHANNEL, 0);
    if (coid == -1) {
        ChannelDestroy(chid);
        return -1;
    }
    *coid_out = coid;
    return 0;
}

void srt_ipc_shutdown(int chid, int coid) {
    if (coid >= 0) ConnectDetach(coid);
    if (chid >= 0) ChannelDestroy(chid);
}

#else
/* Host stub: no QNX microkernel — bridge uses shared-memory protocol via Python */
static int g_stub_chid = 1;
static int g_stub_coid = 2;

int srt_ipc_server_init(int *chid_out) {
    *chid_out = g_stub_chid;
    return 0;
}

int srt_ipc_client_attach(int *coid_out) {
    *coid_out = g_stub_coid;
    return 0;
}

void srt_ipc_shutdown(int chid, int coid) {
    (void)chid;
    (void)coid;
}
#endif
