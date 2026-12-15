#include "sentinel_rt.h"
#include <string.h>
#include <math.h>

bool srt_thresholds_valid(const srt_thresholds_t *th) {
    if (!th) return false;
    if (!(th->temp_limit_c >= SRT_TEMP_LIMIT_MIN_C && th->temp_limit_c <= SRT_TEMP_LIMIT_MAX_C))
        return false;
    if (!(th->vibration_limit >= SRT_VIB_LIMIT_MIN && th->vibration_limit <= SRT_VIB_LIMIT_MAX))
        return false;
    if (th->heartbeat_timeout_ms < SRT_HB_TIMEOUT_MIN_MS ||
        th->heartbeat_timeout_ms > SRT_HB_TIMEOUT_MAX_MS)
        return false;
    if (!isfinite(th->temp_limit_c) || !isfinite(th->vibration_limit))
        return false;
    return true;
}

void srt_state_transition(srt_telemetry_t *t, srt_state_t next) {
    /* Deterministic transitions only */
    if (t->state == next) return;
    if (t->safe_stop_latched && next != SRT_STATE_SAFE_STOP && next != SRT_STATE_RECOVERING) {
        /* Cannot leave safe-stop without explicit reset path */
        if (next == SRT_STATE_RUNNING || next == SRT_STATE_IDLE) return;
    }
    t->state = next;
}

void srt_fault_eval(srt_telemetry_t *t, const srt_thresholds_t *th) {
    uint32_t flags = t->fault_flags;

    if (t->temperature_c >= th->temp_limit_c)
        flags |= SRT_FAULT_OVERTEMP;
    if (t->vibration_rms >= th->vibration_limit)
        flags |= SRT_FAULT_VIBRATION;
    if (t->heartbeat_age_ms >= th->heartbeat_timeout_ms)
        flags |= SRT_FAULT_HEARTBEAT_LOSS;

    if (flags != t->fault_flags) {
        t->fault_flags = flags;
    }

    if (flags != SRT_FAULT_NONE) {
        srt_state_transition(t, SRT_STATE_FAULT);
        srt_safe_stop_engage(t);
    }
}

void srt_fault_inject(srt_telemetry_t *t, uint32_t mask) {
    t->fault_flags |= mask;
    if (mask & SRT_FAULT_OVERTEMP) t->temperature_c = 95.0f;
    if (mask & SRT_FAULT_VIBRATION) t->vibration_rms = 8.5f;
    if (mask & SRT_FAULT_HEARTBEAT_LOSS) t->heartbeat_age_ms = 5000;
    srt_state_transition(t, SRT_STATE_FAULT);
    srt_safe_stop_engage(t);
}

void srt_fault_clear(srt_telemetry_t *t, uint32_t mask) {
    t->fault_flags &= ~mask;
    if (mask & SRT_FAULT_OVERTEMP && t->temperature_c > 60.0f)
        t->temperature_c = 48.0f;
    if (mask & SRT_FAULT_VIBRATION && t->vibration_rms > 2.0f)
        t->vibration_rms = 0.9f;
    if (mask & SRT_FAULT_HEARTBEAT_LOSS)
        t->heartbeat_age_ms = 0;
}
