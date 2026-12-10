# SentinelRT QNX / host Makefile
# Native (on host with SDP env sourced):
#   source ~/qnx800/qnxsdp-env.sh   # Linux
#   # or use QNX Command Prompt / qnxsdp-env.bat on Windows
#   make qnx
# Host demo (MSVC/MinGW/gcc — NOT native QNX):
#   make host

ROOT := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
INCLUDES := -I$(ROOT)include
SRCS := src/main.c src/time_util.c src/telemetry.c src/fault_detector.c \
        src/safe_stop.c src/ipc.c src/watchdog.c
CLIENT_SRCS := src/client_bench.c src/time_util.c src/ipc.c
OUT := out

# Default QNX architecture for QEMU x86_64 Quick Start images
QNX_CC ?= qcc
QNX_VFLAG ?= -Vgcc_ntox86_64

.PHONY: all host qnx client clean check-env

all: host

host:
	mkdir -p $(OUT)
	$(CC) -O2 -Wall -Wextra $(INCLUDES) $(SRCS) -lm -o $(OUT)/sentinel_rt_host

check-env:
	@command -v $(QNX_CC) >/dev/null 2>&1 || (echo "ERROR: $(QNX_CC) not on PATH — source QNX SDP 8.0 env first" && exit 1)
	@test -n "$(QNX_HOST)" || (echo "ERROR: QNX_HOST unset" && exit 1)
	@test -n "$(QNX_TARGET)" || (echo "ERROR: QNX_TARGET unset" && exit 1)
	@$(QNX_CC) -V 2>&1 | head -n 5 || true
	@echo "QNX_HOST=$(QNX_HOST)"
	@echo "QNX_TARGET=$(QNX_TARGET)"

qnx: check-env
	mkdir -p $(OUT)
	$(QNX_CC) $(QNX_VFLAG) -O2 -Wall -Wextra $(INCLUDES) $(SRCS) -o $(OUT)/sentinel_rt_qnx
	@echo "Built $(OUT)/sentinel_rt_qnx for $(QNX_VFLAG)"
	@file $(OUT)/sentinel_rt_qnx 2>/dev/null || true

client: check-env
	mkdir -p $(OUT)
	$(QNX_CC) $(QNX_VFLAG) -O2 -Wall -Wextra $(INCLUDES) $(CLIENT_SRCS) -o $(OUT)/sentinel_rt_client

clean:
	rm -rf $(OUT)
