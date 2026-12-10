#include "sentinel_rt.h"

bool srt_safe_stop_engage(srt_telemetry_t *t) {
    if (!t) return false;
    if (!t->safe_stop_latched) {
        t->safe_stop_latched = true;
        srt_state_transition(t, SRT_STATE_SAFE_STOP);
        return true;
    }
    srt_state_transition(t, SRT_STATE_SAFE_STOP);
    return false;
}

bool srt_safe_stop_reset(srt_telemetry_t *t, uint32_t auth_token) {
    if (!t) return false;
    if (auth_token != SRT_SUPERVISOR_TOKEN) {
        return false;
    }
    if (t->fault_flags != SRT_FAULT_NONE) {
        return false;
    }
    t->safe_stop_latched = false;
    srt_state_transition(t, SRT_STATE_RECOVERING);
    srt_state_transition(t, SRT_STATE_IDLE);
    return true;
}
