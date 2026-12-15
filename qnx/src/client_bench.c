/**
 * Native IPC client + latency / fault harness for QNX target.
 * Build with: make client  (requires SDP env)
 * Usage:
 *   ./sentinel_rt_client [iterations]
 *   ./sentinel_rt_client inject overtemp|vib|hb|clear|reset|status
 */
#include "sentinel_rt.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>

#ifndef __QNX__
int main(void) {
    fprintf(stderr, "This client must be cross-compiled and run on QNX (NATIVE_QNX).\n");
    return 2;
}
#else

static int do_cmd(int coid, uint32_t cmd_id, uint32_t token, uint32_t fault_mask,
                  srt_status_reply_t *reply) {
    srt_command_t cmd;
    memset(&cmd, 0, sizeof(cmd));
    cmd.cmd = cmd_id;
    cmd.auth_token = token;
    cmd.fault_mask = fault_mask;
    return srt_ipc_send_command(coid, &cmd, reply);
}

static int run_fault_matrix(int coid) {
    srt_status_reply_t reply;
    struct {
        const char *name;
        uint32_t mask;
    } cases[] = {
        {"overtemp", SRT_FAULT_OVERTEMP},
        {"vibration", SRT_FAULT_VIBRATION},
        {"heartbeat", SRT_FAULT_HEARTBEAT_LOSS},
    };
    int i;

    /* Ensure running */
    do_cmd(coid, SRT_CMD_START, SRT_SUPERVISOR_TOKEN, 0, &reply);
    printf("start: accepted=%d state=%d msg=%s\n", (int)reply.accepted, (int)reply.state, reply.message);

    for (i = 0; i < (int)(sizeof(cases) / sizeof(cases[0])); i++) {
        do_cmd(coid, SRT_CMD_INJECT_FAULT, SRT_OPERATOR_TOKEN, cases[i].mask, &reply);
        printf("inject_%s: accepted=%d state=%d faults=0x%X latch=%d msg=%s\n",
               cases[i].name, (int)reply.accepted, (int)reply.state, reply.fault_flags,
               (int)reply.safe_stop_latched, reply.message);

        /* unauthorized reset must fail */
        do_cmd(coid, SRT_CMD_RESET, SRT_OPERATOR_TOKEN, 0, &reply);
        printf("unauth_reset_after_%s: accepted=%d msg=%s\n",
               cases[i].name, (int)reply.accepted, reply.message);

        /* clear + supervisor reset */
        do_cmd(coid, SRT_CMD_CLEAR_FAULT, SRT_OPERATOR_TOKEN, cases[i].mask, &reply);
        printf("clear_%s: accepted=%d state=%d\n", cases[i].name, (int)reply.accepted, (int)reply.state);
        do_cmd(coid, SRT_CMD_RESET, SRT_SUPERVISOR_TOKEN, 0, &reply);
        printf("supervisor_reset_after_%s: accepted=%d state=%d latch=%d msg=%s\n",
               cases[i].name, (int)reply.accepted, (int)reply.state,
               (int)reply.safe_stop_latched, reply.message);
    }

    /* concurrent inject */
    do_cmd(coid, SRT_CMD_INJECT_FAULT, SRT_OPERATOR_TOKEN,
           SRT_FAULT_OVERTEMP | SRT_FAULT_VIBRATION, &reply);
    printf("inject_concurrent: accepted=%d state=%d faults=0x%X latch=%d\n",
           (int)reply.accepted, (int)reply.state, reply.fault_flags, (int)reply.safe_stop_latched);
    do_cmd(coid, SRT_CMD_CLEAR_FAULT, SRT_OPERATOR_TOKEN,
           SRT_FAULT_OVERTEMP | SRT_FAULT_VIBRATION, &reply);
    do_cmd(coid, SRT_CMD_RESET, SRT_SUPERVISOR_TOKEN, 0, &reply);
    printf("recover_concurrent: accepted=%d state=%d latch=%d\n",
           (int)reply.accepted, (int)reply.state, (int)reply.safe_stop_latched);
    return 0;
}

int main(int argc, char **argv) {
    int iterations = 200;
    int coid = -1;
    srt_command_t cmd;
    srt_status_reply_t reply;
    int64_t *samples;
    int i;
    int64_t sum = 0;
    int ok = 0;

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

    if (argc > 1 && strcmp(argv[1], "fault") == 0) {
        int rc = run_fault_matrix(coid);
        srt_ipc_shutdown(-1, coid);
        return rc;
    }

    if (argc > 1 && strcmp(argv[1], "status") == 0) {
        do_cmd(coid, SRT_CMD_GET_TELEMETRY, 0, 0, &reply);
        printf("state=%d faults=0x%X latch=%d latency_ns=%lld msg=%s\n",
               (int)reply.state, reply.fault_flags, (int)reply.safe_stop_latched,
               (long long)reply.latency_ns, reply.message);
        srt_ipc_shutdown(-1, coid);
        return 0;
    }

    if (argc > 1) {
        iterations = atoi(argv[1]);
        if (iterations < 1) iterations = 1;
        if (iterations > 100000) iterations = 100000;
    }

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
}
#endif
