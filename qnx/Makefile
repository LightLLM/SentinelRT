# SentinelRT QNX / host Makefile
# Native: source QNX SDP env then `make qnx`
# Host demo: `make host`

ROOT := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
INCLUDES := -I$(ROOT)include
SRCS := src/main.c src/time_util.c src/telemetry.c src/fault_detector.c \
        src/safe_stop.c src/ipc.c src/watchdog.c
OUT := out

.PHONY: all host qnx clean

all: host

host:
	mkdir -p $(OUT)
	$(CC) -O2 -Wall -Wextra $(INCLUDES) $(SRCS) -lm -o $(OUT)/sentinel_rt_host

qnx:
	ifndef QNX_HOST
		$(error QNX_HOST not set — source QNX SDP 8.0 env)
	endif
	mkdir -p $(OUT)
	qcc -Vgcc_ntox86_64 -O2 -Wall $(INCLUDES) $(SRCS) -o $(OUT)/sentinel_rt_qnx

clean:
	rm -rf $(OUT)
