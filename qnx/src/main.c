/**
 * SentinelRT QNX native fault-detection engine.
 *
 * On QNX: message-passing server with timer-pulse watchdog.
 * On host: single-process demo loop (protocol parity with simulator).
 *
 * NOT a certified industrial safety system.
 */
#include "sentinel_rt.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

#ifdef __QNX__
#include <sys/neutrino.h>
#include <unistd.h>
#else
#if defined(_WIN32)
#include <windows.h>
#define sleep_ms(ms) Sleep(ms)
#else
#include <unistd.h>
#define sleep_ms(ms) usleep((ms) * 1000)
#endif
#endif

static srt_thresholds_t g_th = {
    .temp_c = 0,
    .vibration_rms = 0,
    .heartbeat_ms = 0,
    .temp_limit_c = 75.0f,
    .vibration_limit = 4.0f,
    .heartbeat_timeout_ms = 500
};

static void handle_command(srt_telemetry_t *tel, const srt_command_t *cmd,
                           srt_status_reply_t *reply) {
    int64_t t0 = srt_mono_ns();
    memset(reply, 0, sizeof(*reply));
    reply->request_mono_ns = t0;
    reply->accepted = true;

    switch (cmd->cmd) {
    case SRT_CMD_START:
        if (!tel->safe_stop_latched && tel->fault_flags == SRT_FAULT_NONE) {
            srt_state_transition(tel, SRT_STATE_RUNNING);
            snprintf(reply->message, sizeof(reply->message), "started");
        } else {
            reply->accepted = false;
            snprintf(reply->message, sizeof(reply->message), "blocked_by_fault");
        }
        break;
    case SRT_CMD_STOP:
        srt_state_transition(tel, SRT_STATE_IDLE);
        snprintf(reply->message, sizeof(reply->message), "stopped");
        break;
    case SRT_CMD_INJECT_FAULT:
        srt_fault_inject(tel, cmd->fault_mask);
        snprintf(reply->message, sizeof(reply->message), "fault_injected");
        break;
    case SRT_CMD_CLEAR_FAULT:
        srt_fault_clear(tel, cmd->fault_mask);
        snprintf(reply->message, sizeof(reply->message), "fault_cleared");
        break;
    case SRT_CMD_RESET:
        if (!srt_safe_stop_reset(tel, cmd->auth_token)) {
            reply->accepted = false;
            snprintf(reply->message, sizeof(reply->message), "reset_denied");
        } else {
            snprintf(reply->message, sizeof(reply->message), "reset_ok");
        }
        break;
    case SRT_CMD_SET_THRESHOLDS:
        g_th = cmd->thresholds;
        snprintf(reply->message, sizeof(reply->message), "thresholds_set");
        break;
    default:
        reply->accepted = false;
        snprintf(reply->message, sizeof(reply->message), "unknown_cmd");
        break;
    }

    reply->reply_mono_ns = srt_mono_ns();
    reply->latency_ns = reply->reply_mono_ns - t0;
    reply->fault_flags = tel->fault_flags;
    reply->state = tel->state;
    reply->safe_stop_latched = tel->safe_stop_latched;
    reply->seq = tel->seq;
}

#ifdef __QNX__
int main(int argc, char **argv) {
    (void)argc; (void)argv;
    int chid = -1, timer_id = -1;
    srt_telemetry_t tel;
    srt_telemetry_init(&tel, "CELL-A1");

    if (srt_ipc_server_init(&chid) != 0) {
        perror("ChannelCreate");
        return 1;
    }
    if (srt_watchdog_arm(chid, &timer_id, 50) != 0) {
        perror("watchdog");
        return 1;
    }

    fprintf(stderr, "[SentinelRT] NATIVE_QNX engine online chid=%d\n", chid);
    srt_state_transition(&tel, SRT_STATE_RUNNING);

    for (;;) {
        struct _pulse pulse;
        srt_command_t cmd;
        srt_status_reply_t reply;
        int rcvid = MsgReceive(chid, &cmd, sizeof(cmd), NULL);

        if (rcvid == 0) {
            /* Pulse — watchdog / timer tick */
            memcpy(&pulse, &cmd, sizeof(pulse) < sizeof(cmd) ? sizeof(pulse) : sizeof(cmd));
            tel.heartbeat_age_ms += 50;
            srt_telemetry_tick(&tel, &g_th, 0.05);
            continue;
        }
        if (rcvid > 0) {
            handle_command(&tel, &cmd, &reply);
            MsgReply(rcvid, 0, &reply, sizeof(reply));
        }
    }
    return 0;
}
#else
int main(int argc, char **argv) {
    (void)argc; (void)argv;
    srt_telemetry_t tel;
    srt_telemetry_init(&tel, "CELL-A1");
    srt_state_transition(&tel, SRT_STATE_RUNNING);

    fprintf(stderr, "[SentinelRT] HOST_SIM engine (not native QNX)\n");
    fprintf(stderr, "seq,temp_c,vib,hb_ms,faults,state,safe_stop,latency_ns\n");

    for (int i = 0; i < 40; i++) {
        int64_t t0 = srt_mono_ns();
        srt_telemetry_tick(&tel, &g_th, 0.05);
        /* Demo: inject overtemp at tick 20 */
        if (i == 20) srt_fault_inject(&tel, SRT_FAULT_OVERTEMP);
        if (i == 30) {
            srt_fault_clear(&tel, SRT_FAULT_OVERTEMP);
            srt_command_t cmd = {0};
            cmd.cmd = SRT_CMD_RESET;
            cmd.auth_token = 0xA11CED00u;
            srt_status_reply_t reply;
            handle_command(&tel, &cmd, &reply);
        }
        int64_t lat = srt_mono_ns() - t0;
        printf("%u,%.2f,%.3f,%u,0x%X,%d,%d,%lld\n",
               tel.seq, tel.temperature_c, tel.vibration_rms,
               tel.heartbeat_age_ms, tel.fault_flags, (int)tel.state,
               (int)tel.safe_stop_latched, (long long)lat);
        sleep_ms(50);
    }
    return 0;
}
#endif
