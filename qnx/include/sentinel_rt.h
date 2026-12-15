/**
 * SentinelRT — Industrial Real-Time Fault Detection and Recovery
 * QNX 8.0 native engine public API and shared protocol definitions.
 *
 * Demonstration / hackathon prototype — NOT a certified industrial safety system.
 * All actuator/safe-stop behavior is SIMULATED only.
 */
#ifndef SENTINEL_RT_H
#define SENTINEL_RT_H

#include <stdint.h>
#include <stdbool.h>

#ifdef __QNX__
#include <sys/neutrino.h>
#else
#ifndef _PULSE_CODE_MINAVAIL
#define _PULSE_CODE_MINAVAIL 0
#endif
#endif

#ifdef __cplusplus
extern "C" {
#endif

#define SRT_PROTOCOL_VERSION 1
#define SRT_MAX_CELL_NAME    32
#define SRT_CHANNEL_NAME     "sentinelrt.engine"
#define SRT_SUPERVISOR_TOKEN 0xA11CED00u

/* Demo operator token — inject/clear only; cannot reset/start after latch/shutdown */
#define SRT_OPERATOR_TOKEN   0x0DEA7001u

#define SRT_PULSE_CODE_TIMER  (_PULSE_CODE_MINAVAIL + 1)
#define SRT_PULSE_CODE_WATCH  (_PULSE_CODE_MINAVAIL + 2)

#define SRT_FAULT_NONE           0u
#define SRT_FAULT_OVERTEMP       (1u << 0)
#define SRT_FAULT_VIBRATION      (1u << 1)
#define SRT_FAULT_HEARTBEAT_LOSS (1u << 2)

#define SRT_TEMP_LIMIT_MIN_C     0.0f
#define SRT_TEMP_LIMIT_MAX_C     200.0f
#define SRT_VIB_LIMIT_MIN        0.0f
#define SRT_VIB_LIMIT_MAX        100.0f
#define SRT_HB_TIMEOUT_MIN_MS    50u
#define SRT_HB_TIMEOUT_MAX_MS    60000u
#define SRT_RECV_TIMEOUT_MS      200u
#define SRT_WATCHDOG_PERIOD_MS   50u

typedef enum {
    SRT_STATE_BOOT = 0,
    SRT_STATE_IDLE,
    SRT_STATE_RUNNING,
    SRT_STATE_FAULT,
    SRT_STATE_SAFE_STOP,
    SRT_STATE_RECOVERING
} srt_state_t;

typedef enum {
    SRT_MSG_TELEMETRY = 100,
    SRT_MSG_COMMAND   = 101,
    SRT_MSG_STATUS    = 102,
    SRT_MSG_LATENCY   = 103,
    SRT_MSG_HANDSHAKE = 104
} srt_msg_type_t;

typedef enum {
    SRT_CMD_NOP = 0,
    SRT_CMD_START,
    SRT_CMD_STOP,
    SRT_CMD_INJECT_FAULT,
    SRT_CMD_CLEAR_FAULT,
    SRT_CMD_RESET,
    SRT_CMD_SET_THRESHOLDS,
    SRT_CMD_GET_TELEMETRY,
    SRT_CMD_HANDSHAKE,
    SRT_CMD_SHUTDOWN
} srt_cmd_t;

typedef struct {
    float temp_c;
    float vibration_rms;
    uint32_t heartbeat_ms;
    float temp_limit_c;
    float vibration_limit;
    uint32_t heartbeat_timeout_ms;
} srt_thresholds_t;

typedef struct {
    uint32_t seq;
    int64_t  mono_ns;
    float    temperature_c;
    float    vibration_rms;
    uint32_t heartbeat_age_ms;
    uint32_t fault_flags;
    srt_state_t state;
    bool     safe_stop_latched;
    char     cell_name[SRT_MAX_CELL_NAME];
} srt_telemetry_t;

typedef struct {
    srt_cmd_t cmd;
    uint32_t  fault_mask;
    uint32_t  auth_token;
    srt_thresholds_t thresholds;
} srt_command_t;

typedef struct {
    uint32_t seq;
    int64_t  request_mono_ns;
    int64_t  reply_mono_ns;
    int64_t  latency_ns;
    uint32_t fault_flags;
    srt_state_t state;
    bool     safe_stop_latched;
    bool     accepted;
    uint32_t protocol_version;
    char     message[64];
    srt_telemetry_t telemetry;
} srt_status_reply_t;

int  srt_ipc_server_init(int *chid_out);
int  srt_ipc_client_attach(int *coid_out);
void srt_ipc_shutdown(int chid, int coid);
int  srt_ipc_send_command(int coid, const srt_command_t *cmd, srt_status_reply_t *reply);

int64_t srt_mono_ns(void);

void srt_telemetry_init(srt_telemetry_t *t, const char *cell_name);
void srt_telemetry_tick(srt_telemetry_t *t, const srt_thresholds_t *th, double dt_s);

void srt_fault_eval(srt_telemetry_t *t, const srt_thresholds_t *th);
void srt_fault_inject(srt_telemetry_t *t, uint32_t mask);
void srt_fault_clear(srt_telemetry_t *t, uint32_t mask);

bool srt_safe_stop_engage(srt_telemetry_t *t);
bool srt_safe_stop_reset(srt_telemetry_t *t, uint32_t auth_token);

void srt_state_transition(srt_telemetry_t *t, srt_state_t next);

bool srt_thresholds_valid(const srt_thresholds_t *th);

/* Watchdog retains ConnectAttach coid until disarm */
int  srt_watchdog_arm(int chid, int *timer_id_out, int *pulse_coid_out, uint32_t period_ms);
void srt_watchdog_disarm(int timer_id, int pulse_coid);

#ifdef __cplusplus
}
#endif

#endif /* SENTINEL_RT_H */
