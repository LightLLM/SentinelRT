#include "sentinel_rt.h"

/* Demo supervisor token — production would use secure auth channel */
#define SRT_SUPERVISOR_TOKEN 0xA11CED00u

bool srt_safe_stop_engage(srt_telemetry_t *t) {
    if (!t->safe_stop_latched) {
        t->safe_stop_latched = true;
        srt_state_transition(t, SRT_STATE_SAFE_STOP);
        return true;
    }
    srt_state_transition(t, SRT_STATE_SAFE_STOP);
    return false;
}

bool srt_safe_stop_reset(srt_telemetry_t *t, uint32_t auth_token) {
    if (auth_token != SRT_SUPERVISOR_TOKEN) {
        return false; /* unauthorized reset rejected */
    }
    if (t->fault_flags != SRT_FAULT_NONE) {
        return false; /* must clear faults before reset */
    }
    t->safe_stop_latched = false;
    srt_state_transition(t, SRT_STATE_RECOVERING);
    srt_state_transition(t, SRT_STATE_IDLE);
    return true;
}
