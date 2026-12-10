#include "sentinel_rt.h"
#include <math.h>
#include <string.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

void srt_telemetry_init(srt_telemetry_t *t, const char *cell_name) {
    memset(t, 0, sizeof(*t));
    t->state = SRT_STATE_BOOT;
    t->temperature_c = 42.0f;
    t->vibration_rms = 0.8f;
    t->heartbeat_age_ms = 0;
    if (cell_name) {
        strncpy(t->cell_name, cell_name, SRT_MAX_CELL_NAME - 1);
    } else {
        strncpy(t->cell_name, "CELL-A1", SRT_MAX_CELL_NAME - 1);
    }
    t->mono_ns = srt_mono_ns();
    srt_state_transition(t, SRT_STATE_IDLE);
}

void srt_telemetry_tick(srt_telemetry_t *t, const srt_thresholds_t *th, double dt_s) {
    static double phase;
    if (t->safe_stop_latched || t->state == SRT_STATE_SAFE_STOP) {
        /* Latched safe-stop: freeze actuators, hold last sensor snapshot decay */
        t->vibration_rms *= 0.95f;
        if (t->vibration_rms < 0.1f) t->vibration_rms = 0.1f;
        t->heartbeat_age_ms += (uint32_t)(dt_s * 1000.0);
        t->mono_ns = srt_mono_ns();
        t->seq++;
        return;
    }

    phase += dt_s;
    /* Simulated industrial robot joint thermal / vibration profile */
    float load = (t->state == SRT_STATE_RUNNING) ? 1.0f : 0.25f;
    t->temperature_c = 40.0f + 8.0f * load + 2.5f * (float)sin(phase * 0.35);
    t->vibration_rms = 0.6f * load + 0.25f * (float)fabs(sin(phase * 2.1));
    t->heartbeat_age_ms = 0; /* refreshed by heartbeat task when healthy */
    t->mono_ns = srt_mono_ns();
    t->seq++;

    if (th) {
        srt_fault_eval(t, th);
    }
}
