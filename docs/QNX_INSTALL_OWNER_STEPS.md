# QNX SDP 8.0 Install Steps

**Project status:** SDP + QSTI + QEMU native proof **completed** on the competition workstation  
(`C:\Users\mnisa\qnx800`, evidence in `docs/native-test-results/`).

Use this guide to **reproduce** the install on another machine:

Official sources only (no unauthorized images):

1. https://qnx.software/en/developers/get-started/qnx-everywhere  
2. https://www.qnx.com/getqnx  
3. https://www.qnx.com/developers/docs/8.0/com.qnx.doc.qnxsdp.quickstart/topic/install_host.html  
4. https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.target_images/topic/qsti_qemu/about.html  

## Steps requiring your approval / interaction

1. **Create or log in to a myQNX account** (browser authentication — owner only).
2. **Request / accept the QNX Everywhere non-commercial license** and deploy it in myQNX License Manager.
3. **Download and install QNX Software Center (QSC)** (may require admin rights).
4. **Install QNX SDP 8.0 (`qnx800`)** via QSC.
5. **For QEMU Quick Start Target Image:** install package `com.qnx.qnx800.quickstart.qemu` on **Ubuntu 22.04 or 24.04** (native Linux or WSL2 Ubuntu). Windows host alone is not the documented QSTI host.
6. Install QEMU packages on that Ubuntu environment per official docs.
7. `source ~/qnx800/qnxsdp-env.sh`, unpack image, `mkqnximage --run`.
8. Reply here when `qcc -V` works and a QNX target is reachable — native build/tests will resume immediately.

## After install — commands we will run

```bash
source ~/qnx800/qnxsdp-env.sh
cd qnx && make check-env && make qnx && make client
# Deploy out/sentinel_rt_qnx + out/sentinel_rt_client to target
# Capture docs/native-test-results/*.log with real output
```

**Budget:** $0 (QNX Everywhere non-commercial license).  
**Do not** redistribute proprietary SDP packages in this GitHub repo.
