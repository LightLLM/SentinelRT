#include "sentinel_rt.h"
#include <stdio.h>

#ifdef __QNX__
#include <sys/neutrino.h>
#include <sys/netmgr.h>
#include <time.h>
#include <errno.h>

int srt_watchdog_arm(int chid, int *timer_id_out, uint32_t period_ms) {
    struct sigevent event;
    timer_t timer_id;
    struct itimerspec itime;

    SIGEV_PULSE_INIT(&event, ConnectAttach(ND_LOCAL_NODE, 0, chid,
                     _NTO_SIDE_CHANNEL, 0),
                     SRT_PULSE_CODE_WATCH, 0);

    if (timer_create(CLOCK_MONOTONIC, &event, &timer_id) == -1)
        return -1;

    itime.it_value.tv_sec = period_ms / 1000;
    itime.it_value.tv_nsec = (period_ms % 1000) * 1000000L;
    itime.it_interval = itime.it_value;

    if (timer_settime(timer_id, 0, &itime, NULL) == -1) {
        timer_delete(timer_id);
        return -1;
    }

    *timer_id_out = (int)timer_id;
    return 0;
}

void srt_watchdog_disarm(int timer_id) {
    if (timer_id >= 0)
        timer_delete((timer_t)timer_id);
}

#else
int srt_watchdog_arm(int chid, int *timer_id_out, uint32_t period_ms) {
    (void)chid;
    (void)period_ms;
    *timer_id_out = 1;
    return 0;
}

void srt_watchdog_disarm(int timer_id) {
    (void)timer_id;
}
#endif
