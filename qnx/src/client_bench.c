/**
 * Native IPC client + latency harness for QNX target.
 * Build with: make client  (requires SDP env)
 * Usage: ./sentinel_rt_client [iterations]
 */
#include "sentinel_rt.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>

int main(int argc, char **argv) {
    int iterations = 200;
    int coid = -1;
    srt_command_t cmd;
    srt_status_reply_t reply;
    int64_t *samples;
    int i;
    int64_t sum = 0;
    int ok = 0;

    if (argc > 1) {
        iterations = atoi(argv[1]);
        if (iterations < 1) iterations = 1;
        if (iterations > 100000) iterations = 100000;
    }

#ifndef __QNX__
    fprintf(stderr, "This client must be cross-compiled and run on QNX (NATIVE_QNX).\n");
    return 2;
#else
    if (srt_ipc_client_attach(&coid) != 0) {
        fprintf(stderr, "name_open(%s) failed: %s\n", SRT_CHANNEL_NAME, strerror(errno));
        return 1;
    }

    memset(&cmd, 0, sizeof(cmd));
    cmd.cmd = SRT_CMD_HANDSHAKE;
    if (srt_ipc_send_command(coid, &cmd, &reply) != 0 || !reply.accepted) {
        fprintf(stderr, "handshake failed: %s\n", reply.message);
        srt_ipc_shutdown(-1, coid);
        return 1;
    }
    fprintf(stderr, "handshake ok: %s protocol=%u\n", reply.message, reply.protocol_version);

    samples = calloc((size_t)iterations, sizeof(int64_t));
    if (!samples) {
        srt_ipc_shutdown(-1, coid);
        return 1;
    }

    printf("trial,latency_ns,accepted,state,fault_flags\n");
    for (i = 0; i < iterations; i++) {
        memset(&cmd, 0, sizeof(cmd));
        cmd.cmd = SRT_CMD_GET_TELEMETRY;
        if (srt_ipc_send_command(coid, &cmd, &reply) != 0) {
            fprintf(stderr, "MsgSend failed at %d: %s\n", i, strerror(errno));
            break;
        }
        samples[ok++] = reply.latency_ns;
        sum += reply.latency_ns;
        printf("%d,%lld,%d,%d,0x%X\n",
               i, (long long)reply.latency_ns, (int)reply.accepted,
               (int)reply.state, reply.fault_flags);
    }

    if (ok > 0) {
        /* Simple sort for percentiles */
        for (i = 0; i < ok; i++) {
            for (int j = i + 1; j < ok; j++) {
                if (samples[j] < samples[i]) {
                    int64_t tmp = samples[i];
                    samples[i] = samples[j];
                    samples[j] = tmp;
                }
            }
        }
        fprintf(stderr,
                "NATIVE_QNX IPC latency ns: n=%d min=%lld median=%lld p95=%lld p99=%lld max=%lld mean=%lld\n",
                ok,
                (long long)samples[0],
                (long long)samples[ok / 2],
                (long long)samples[(int)((ok - 1) * 0.95)],
                (long long)samples[(int)((ok - 1) * 0.99)],
                (long long)samples[ok - 1],
                (long long)(sum / ok));
    }

    free(samples);
    srt_ipc_shutdown(-1, coid);
    return ok > 0 ? 0 : 1;
#endif
}
