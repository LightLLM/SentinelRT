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
	@echo "Checking QNX SDP env..."
	@echo "QNX_HOST=$(QNX_HOST)"
	@echo "QNX_TARGET=$(QNX_TARGET)"
	@$(QNX_CC) -V

qnx: check-env
	mkdir -p $(OUT)
	$(QNX_CC) $(QNX_VFLAG) -O2 -Wall -Wextra $(INCLUDES) $(SRCS) -lm -o $(OUT)/sentinel_rt_qnx
	@echo "Built $(OUT)/sentinel_rt_qnx for $(QNX_VFLAG)"

client: check-env
	mkdir -p $(OUT)
	$(QNX_CC) $(QNX_VFLAG) -O2 -Wall -Wextra $(INCLUDES) $(CLIENT_SRCS) -lm -o $(OUT)/sentinel_rt_client

clean:
	rm -rf $(OUT)
