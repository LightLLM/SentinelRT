/**
 * QNX native IPC: ChannelCreate / name_attach / ConnectAttach /
 * MsgSend / MsgReceive / MsgReply
 */
#include "sentinel_rt.h"
#include <stdio.h>
#include <string.h>
#include <errno.h>

#ifdef __QNX__
#include <sys/neutrino.h>
#include <sys/netmgr.h>
#include <sys/iofunc.h>
#include <sys/dispatch.h>

static name_attach_t *g_attach;

int srt_ipc_server_init(int *chid_out) {
    if (!chid_out) {
        errno = EINVAL;
        return -1;
    }
    g_attach = name_attach(NULL, SRT_CHANNEL_NAME, 0);
    if (g_attach == NULL) {
        return -1;
    }
    *chid_out = g_attach->chid;
    return 0;
}

int srt_ipc_client_attach(int *coid_out) {
    if (!coid_out) {
        errno = EINVAL;
        return -1;
    }
    int coid = name_open(SRT_CHANNEL_NAME, 0);
    if (coid == -1) {
        return -1;
    }
    *coid_out = coid;
    return 0;
}

void srt_ipc_shutdown(int chid, int coid) {
    (void)chid;
    if (coid >= 0) {
        name_close(coid);
    }
    if (g_attach) {
        name_detach(g_attach, 0);
        g_attach = NULL;
    }
}

int srt_ipc_send_command(int coid, const srt_command_t *cmd, srt_status_reply_t *reply) {
    if (coid < 0 || !cmd || !reply) {
        errno = EINVAL;
        return -1;
    }
    int status = MsgSend(coid, cmd, sizeof(*cmd), reply, sizeof(*reply));
    if (status == -1) {
        return -1;
    }
    return 0;
}

#else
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

int srt_ipc_send_command(int coid, const srt_command_t *cmd, srt_status_reply_t *reply) {
    (void)coid;
    (void)cmd;
    if (!reply) return -1;
    memset(reply, 0, sizeof(*reply));
    reply->accepted = false;
    snprintf(reply->message, sizeof(reply->message), "host_stub_no_msgsend");
    return -1;
}
#endif
