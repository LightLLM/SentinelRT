#include "sentinel_rt.h"
#include <stdio.h>
#include <errno.h>
#include <stdint.h>

#ifdef __QNX__
#include <sys/neutrino.h>
#include <sys/netmgr.h>
#include <time.h>

int srt_watchdog_arm(int chid, int *timer_id_out, int *pulse_coid_out, uint32_t period_ms) {
    struct sigevent event;
    timer_t timer_id;
    struct itimerspec itime;
    int coid;

    if (!timer_id_out || !pulse_coid_out || period_ms == 0) {
        errno = EINVAL;
        return -1;
    }

    coid = ConnectAttach(ND_LOCAL_NODE, 0, chid, _NTO_SIDE_CHANNEL, 0);
    if (coid == -1) {
        return -1;
    }

    SIGEV_PULSE_INIT(&event, coid, SIGEV_PULSE_PRIO_INHERIT, SRT_PULSE_CODE_WATCH, 0);

    if (timer_create(CLOCK_MONOTONIC, &event, &timer_id) == -1) {
        ConnectDetach(coid);
        return -1;
    }

    itime.it_value.tv_sec = (time_t)(period_ms / 1000u);
    itime.it_value.tv_nsec = (long)((period_ms % 1000u) * 1000000uL);
    itime.it_interval = itime.it_value;

    if (timer_settime(timer_id, 0, &itime, NULL) == -1) {
        timer_delete(timer_id);
        ConnectDetach(coid);
        return -1;
    }

    /* Store opaque timer_t bits in signed int slot used by caller */
    *timer_id_out = (int)(intptr_t)timer_id;
    *pulse_coid_out = coid;
    return 0;
}

void srt_watchdog_disarm(int timer_id, int pulse_coid) {
    if (timer_id >= 0) {
        timer_delete((timer_t)(intptr_t)timer_id);
    }
    if (pulse_coid >= 0) {
        ConnectDetach(pulse_coid);
    }
}

#else
int srt_watchdog_arm(int chid, int *timer_id_out, int *pulse_coid_out, uint32_t period_ms) {
    (void)chid;
    (void)period_ms;
    if (!timer_id_out || !pulse_coid_out) return -1;
    *timer_id_out = 1;
    *pulse_coid_out = 2;
    return 0;
}

void srt_watchdog_disarm(int timer_id, int pulse_coid) {
    (void)timer_id;
    (void)pulse_coid;
}
#endif
