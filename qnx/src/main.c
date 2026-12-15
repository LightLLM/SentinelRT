/**
 * SentinelRT QNX native fault-detection engine.
 *
 * On QNX: named channel server + CLOCK_MONOTONIC timer pulses.
 * On host: labeled HOST_SIM demo loop (not native execution).
 *
 * SIMULATION ONLY — NOT a certified industrial safety system.
 * AI advisors must never call this process; control path is native/local only.
 */
#include "sentinel_rt.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <signal.h>
#include <errno.h>

#ifdef __QNX__
#include <sys/neutrino.h>
#include <sys/netmgr.h>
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

static volatile sig_atomic_t g_run = 1;

static srt_thresholds_t g_th = {
    .temp_c = 0,
    .vibration_rms = 0,
    .heartbeat_ms = 0,
    .temp_limit_c = 75.0f,
    .vibration_limit = 4.0f,
    .heartbeat_timeout_ms = 500
};

static void on_signal(int sig) {
    (void)sig;
    g_run = 0;
}

static bool auth_supervisor(uint32_t token) {
    return token == SRT_SUPERVISOR_TOKEN;
}

static bool auth_operator_or_supervisor(uint32_t token) {
    return token == SRT_OPERATOR_TOKEN || token == SRT_SUPERVISOR_TOKEN;
}

static void handle_command(srt_telemetry_t *tel, const srt_command_t *cmd,
                           srt_status_reply_t *reply) {
    int64_t t0 = srt_mono_ns();
    memset(reply, 0, sizeof(*reply));
    reply->request_mono_ns = t0;
    reply->accepted = true;
    reply->protocol_version = SRT_PROTOCOL_VERSION;

    switch (cmd->cmd) {
    case SRT_CMD_HANDSHAKE:
        snprintf(reply->message, sizeof(reply->message), "NATIVE_QNX");
        reply->telemetry = *tel;
        break;
    case SRT_CMD_GET_TELEMETRY:
        snprintf(reply->message, sizeof(reply->message), "telemetry");
        reply->telemetry = *tel;
        break;
    case SRT_CMD_START:
        /* Privileged: supervisor only — prevents AI/dashboard from forcing start */
        if (!auth_supervisor(cmd->auth_token)) {
            reply->accepted = false;
            snprintf(reply->message, sizeof(reply->message), "auth_required");
            break;
        }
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
        /* Demo inject requires operator or supervisor token */
        if (!auth_operator_or_supervisor(cmd->auth_token)) {
            reply->accepted = false;
            snprintf(reply->message, sizeof(reply->message), "auth_required");
            break;
        }
        srt_fault_inject(tel, cmd->fault_mask);
        snprintf(reply->message, sizeof(reply->message), "fault_injected");
        break;
    case SRT_CMD_CLEAR_FAULT:
        if (!auth_operator_or_supervisor(cmd->auth_token)) {
            reply->accepted = false;
            snprintf(reply->message, sizeof(reply->message), "auth_required");
            break;
        }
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
        if (!auth_supervisor(cmd->auth_token)) {
            reply->accepted = false;
            snprintf(reply->message, sizeof(reply->message), "auth_required");
            break;
        }
        if (!srt_thresholds_valid(&cmd->thresholds)) {
            reply->accepted = false;
            snprintf(reply->message, sizeof(reply->message), "invalid_thresholds");
            break;
        }
        g_th = cmd->thresholds;
        snprintf(reply->message, sizeof(reply->message), "thresholds_set");
        break;
    case SRT_CMD_SHUTDOWN:
        if (!auth_supervisor(cmd->auth_token)) {
            reply->accepted = false;
            snprintf(reply->message, sizeof(reply->message), "auth_required");
            break;
        }
        g_run = 0;
        snprintf(reply->message, sizeof(reply->message), "shutting_down");
        break;
    case SRT_CMD_NOP:
        snprintf(reply->message, sizeof(reply->message), "nop");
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
static void reject_message(int rcvid, const char *why) {
    srt_status_reply_t reply;
    memset(&reply, 0, sizeof(reply));
    reply.accepted = false;
    reply.protocol_version = SRT_PROTOCOL_VERSION;
    snprintf(reply.message, sizeof(reply.message), "%s", why ? why : "rejected");
    (void)MsgReply(rcvid, 0, &reply, sizeof(reply));
}

int main(int argc, char **argv) {
    (void)argc;
    (void)argv;
    int chid = -1;
    int timer_id = -1;
    int pulse_coid = -1;
    srt_telemetry_t tel;
    int64_t last_tick_ns;
    uint32_t watchdog_misses = 0;

    signal(SIGINT, on_signal);
    signal(SIGTERM, on_signal);

    srt_telemetry_init(&tel, "CELL-A1");
    last_tick_ns = srt_mono_ns();

    if (srt_ipc_server_init(&chid) != 0) {
        fprintf(stderr, "Channel/name_attach failed: %s\n", strerror(errno));
        return 1;
    }
    if (srt_watchdog_arm(chid, &timer_id, &pulse_coid, SRT_WATCHDOG_PERIOD_MS) != 0) {
        fprintf(stderr, "watchdog arm failed: %s\n", strerror(errno));
        srt_ipc_shutdown(chid, -1);
        return 1;
    }

    fprintf(stderr,
            "[SentinelRT] NATIVE_QNX engine online name=%s chid=%d "
            "(SIMULATION ONLY — not a certified safety system)\n",
            SRT_CHANNEL_NAME, chid);
    srt_state_transition(&tel, SRT_STATE_RUNNING);

    while (g_run) {
        /* Receive buffer zeroed every iteration */
        union {
            struct _pulse pulse;
            srt_command_t cmd;
            uint8_t raw[sizeof(srt_command_t) + 64];
        } msg;
        srt_status_reply_t reply;
        struct _msg_info info;
        uint64_t timeout_ns;
        int rcvid;

        memset(&msg, 0, sizeof(msg));
        memset(&info, 0, sizeof(info));

        /* Bounded MsgReceive using TimerTimeout(_NTO_TIMEOUT_RECEIVE) */
        timeout_ns = (uint64_t)SRT_RECV_TIMEOUT_MS * 1000000ull;
        if (TimerTimeout(CLOCK_MONOTONIC, _NTO_TIMEOUT_RECEIVE, NULL,
                         &timeout_ns, NULL) == -1) {
            fprintf(stderr, "TimerTimeout failed: %s\n", strerror(errno));
            /* Preserve latch; continue without aborting control loop */
        }

        rcvid = MsgReceive(chid, &msg, sizeof(msg), &info);

        if (rcvid == -1) {
            if (errno == EINTR) {
                continue;
            }
            if (errno == ETIMEDOUT) {
                /*
                 * No message within receive window. Measure elapsed time with
                 * CLOCK_MONOTONIC; do not assume a pulse arrived. Preserve latch.
                 */
                int64_t now = srt_mono_ns();
                double dt = (double)(now - last_tick_ns) / 1e9;
                if (dt < 0.0) dt = 0.0;
                if (dt > 1.0) dt = 1.0; /* clamp pathological gaps */
                if (dt >= (SRT_WATCHDOG_PERIOD_MS / 1000.0) * 1.5) {
                    watchdog_misses++;
                    /* Missed pulse delivery — age heartbeat; keep latch intact */
                    tel.heartbeat_age_ms += (uint32_t)(dt * 1000.0);
                    srt_fault_eval(&tel, &g_th);
                }
                last_tick_ns = now;
                continue;
            }
            fprintf(stderr, "MsgReceive failed: %s\n", strerror(errno));
            /* Do not clear safe-stop on transport errors */
            break;
        }

        if (rcvid == 0) {
            /* Kernel pulse (timer / system). Distinguish by pulse.code. */
            int code = msg.pulse.code;
            int64_t now = srt_mono_ns();
            double dt = (double)(now - last_tick_ns) / 1e9;
            if (dt < 0.0) dt = 0.0;
            if (dt > 1.0) dt = 1.0;
            last_tick_ns = now;

            if (code == SRT_PULSE_CODE_WATCH || code == SRT_PULSE_CODE_TIMER) {
                srt_telemetry_tick(&tel, &g_th, dt > 0.0 ? dt : (SRT_WATCHDOG_PERIOD_MS / 1000.0));
            } else if (code < _PULSE_CODE_MINAVAIL) {
                /* System-generated pulse — ignore; preserve latch */
                (void)watchdog_misses;
            } else {
                /* Unknown user pulse — ignore; preserve latch */
            }
            continue;
        }

        if (rcvid > 0) {
            /* Validate length via MsgInfo (info filled by MsgReceive) */
            if (info.msglen < (int)sizeof(srt_command_t)) {
                reject_message(rcvid, "short_message");
                continue;
            }
            if (info.msglen > (int)sizeof(srt_command_t)) {
                /* Oversized: accept only the leading command struct; reject extras */
                reject_message(rcvid, "oversized_message");
                continue;
            }

            /* Exact-size command path */
            if (msg.cmd.cmd < SRT_CMD_NOP || msg.cmd.cmd > SRT_CMD_SHUTDOWN) {
                reject_message(rcvid, "malformed_cmd");
                continue;
            }

            handle_command(&tel, &msg.cmd, &reply);
            if (MsgReply(rcvid, 0, &reply, sizeof(reply)) == -1) {
                fprintf(stderr, "MsgReply failed: %s\n", strerror(errno));
            }
        }
    }

    srt_watchdog_disarm(timer_id, pulse_coid);
    srt_ipc_shutdown(chid, -1);
    fprintf(stderr, "[SentinelRT] NATIVE_QNX engine shutdown complete (misses=%u)\n",
            watchdog_misses);
    return 0;
}
#else
int main(int argc, char **argv) {
    (void)argc;
    (void)argv;
    srt_telemetry_t tel;
    int64_t last = srt_mono_ns();
    srt_telemetry_init(&tel, "CELL-A1");
    srt_state_transition(&tel, SRT_STATE_RUNNING);

    fprintf(stderr, "[SentinelRT] HOST_SIM engine (not native QNX)\n");
    fprintf(stderr, "seq,temp_c,vib,hb_ms,faults,state,safe_stop,latency_ns,dt_s\n");

    for (int i = 0; i < 40; i++) {
        int64_t now = srt_mono_ns();
        double dt = (double)(now - last) / 1e9;
        if (dt <= 0.0) dt = 0.05;
        last = now;
        int64_t t0 = srt_mono_ns();
        srt_telemetry_tick(&tel, &g_th, dt);
        if (i == 20) srt_fault_inject(&tel, SRT_FAULT_OVERTEMP);
        if (i == 30) {
            srt_fault_clear(&tel, SRT_FAULT_OVERTEMP);
            srt_command_t cmd;
            srt_status_reply_t reply;
            memset(&cmd, 0, sizeof(cmd));
            cmd.cmd = SRT_CMD_RESET;
            cmd.auth_token = SRT_SUPERVISOR_TOKEN;
            handle_command(&tel, &cmd, &reply);
        }
        int64_t lat = srt_mono_ns() - t0;
        printf("%u,%.2f,%.3f,%u,0x%X,%d,%d,%lld,%.4f\n",
               tel.seq, tel.temperature_c, tel.vibration_rms,
               tel.heartbeat_age_ms, tel.fault_flags, (int)tel.state,
               (int)tel.safe_stop_latched, (long long)lat, dt);
        sleep_ms(50);
    }
    return 0;
}
#endif
