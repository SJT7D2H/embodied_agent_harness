# Host inventory — primary machine

Recorded 2026-12-14 (Asia/Shanghai). Commands were run from Windows PowerShell 7.6.4 on the machine
itself; the Linux side was read through `wsl -d Ubuntu-24.04 -u sjt -- bash -lc <cmd>`.

This machine is **DESKTOP-R3V04NQ**, the only machine available to the session, so it is the
**primary machine**: every timing number reported in later phases comes from here unless a row says
otherwise.

## Identity

| Item | Value | How it was read |
| --- | --- | --- |
| Hostname (Windows) | `DESKTOP-R3V04NQ` | environment `<environment-list>` |
| Windows edition | Windows 11 Pro (Chinese (Simplified) edition; `ProductName` registry string says `Windows 10 Pro`) | `Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'` |
| Windows version | `DisplayVersion 25H2`, `CurrentBuild 26200`, `UBR 9974` | same registry key |
| Windows build (full) | `10.0.26200.9974` | `wsl --version` → `Windows: 10.0.26200.9974` |
| CPU | `AMD Ryzen 9 7900X 12-Core Processor` — 12 cores / 24 logical, `MaxClockSpeed 4701` | `Get-CimInstance Win32_Processor` |
| RAM | 4 × `17179869184` bytes (16 GiB) `Speed 5600`, `PartNumber VAM5UH68C34AG-DGUPBA` → **64 GiB** total (`63.04` GiB usable) | `Get-CimInstance Win32_PhysicalMemory`, `Win32_ComputerSystem.TotalPhysicalMemory` |
| GPU | `NVIDIA GeForce RTX 4090 D` | `nvidia-smi` |
| VRAM | `24564MiB` (24 GiB) | `nvidia-smi` |
| GPU driver (NVIDIA string) | `610.88` (`NVIDIA-SMI 610.88`) | `nvidia-smi` |
| GPU driver (Windows string) | `32.0.16.1088`, driver date `2026/7/22` | `Get-CimInstance Win32_PnPSignedDriver` |
| iGPU | `AMD Radeon(TM) Graphics` (`32.0.21030.2001`), 512 MB reported adapter RAM | `Get-CimInstance Win32_VideoController` |
| Remote-desktop display adapters | `OrayIddDriver Device`, `GameViewer Virtual Display Adapter` | `Get-CimInstance Win32_VideoController` |
| Active power plan | Balanced (`381b4222-f694-41f0-9685-ff5bb260df2e`) | `powercfg /getactivescheme` |
| Display mode at inventory | `2560 x 1440` | `Win32_VideoController.VideoModeDescription` |

The two virtual display adapters belong to remote-access software that was running during the session
(Oray Sunlogin `AweSun.exe`, GameViewer). They are not used for rendering; `nvidia-smi` confirms the
4090 D is the rendering device (`WDDM`, `24564MiB`, ~1.9 GiB resident from desktop apps).

## Storage

| Volume | Used | Free |
| --- | ---: | ---: |
| `C:` | 207.9 GB | 90.4 GB |
| `D:` | 647.4 GB | 352.6 GB |
| `E:` | 118.0 GB | 445.3 GB |
| WSL ext4 root (`/dev/sdd`, 1007 G) | 40 G | 917 G |

The roadmap asks for ~100 GB free; the WSL filesystem alone has 917 GB free, so the constraint is
satisfied. Project source, builds and logs live in the Linux filesystem
(`/home/sjt/embodied_agent_harness`), never under `/mnt/c` or `/mnt/d`.

## WSL 2

| Item | Value | Source |
| --- | --- | --- |
| WSL version | `2.7.12.0` | `wsl --version` |
| Kernel | `6.18.33.2-2` (`uname -a`: `6.18.33.2-microsoft-standard-WSL2`) | `wsl --version`, `uname -a` |
| WSLg | `1.0.73.2` | `wsl --version` |
| Direct3D | `1.611.1-81528511` | `wsl --version` |
| DXCore | `10.0.26100.1-240331-1435.ge-release` | `wsl --version` |
| Distribution | `Ubuntu-24.04`, `PRETTY_NAME="Ubuntu 24.04.4 LTS"`, version 2 | `wsl -l -v`, `/etc/os-release` |
| Linux kernel inside WSL | `Linux DESKTOP-R3V04NQ 6.18.33.2-microsoft-standard-WSL2` | `uname -a` |
| vCPU seen by Linux | 24 | `nproc` |
| Memory seen by Linux | `47Gi` total, `32Gi` swap | `free -h` |
| systemd | enabled (`[boot] systemd=true` in `/etc/wsl.conf`) | `cat /etc/wsl.conf` |
| User | `sjt` (uid 1000), member of `sudo`, `docker` | `id` |

`%UserProfile%\.wslconfig` (already present on this machine, unchanged by Phase 0 except as noted below):

```ini
[wsl2]
memory=48GB
swap=32GB
vmIdleTimeout=-1

networkingMode=mirrored
autoProxy=true
dnsTunneling=true
```

48 GB to the VM leaves ~16 GB for Windows (VS Code, browser, the agent itself) — within the
"leave at least 6–8 GB for Windows" rule in `04` §5, and `free -h` confirms Linux sees `47Gi` of the
configured 48 GB.

## Graphics and network notes that later phases depend on

- `glxinfo -B` **without** extra environment variables reports `llvmpipe (LLVM 20.1.2, 256 bits)`
  (`Accelerated: no`) — i.e. software rendering. Mesa 25.2.8 does ship `d3d12_dri.so` and
  `/dev/dxg` is present (`crw-rw-rw- 1 root root 10, 258`), but the loader does not pick D3D12 by
  itself in this distribution.
- With `GALLIUM_DRIVER=d3d12` the renderer becomes `D3D12 (AMD Radeon(TM) Graphics)` and with
  `GALLIUM_DRIVER=d3d12 MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA` it becomes
  `D3D12 (NVIDIA GeForce RTX 4090 D)`, both `Accelerated: yes`.
- Outbound HTTP goes through a local proxy (`http_proxy=http://127.0.0.1:7897`, `autoProxy=true`);
  `apt`, `pip` and `curl` inherit it from the interactive shell. This is why GitHub API calls and
  `packages.ros.org` work from inside WSL.

## Power and timing policy

Timing runs are taken with the *Balanced* plan, machine plugged in, no other GPU render load beyond the
desktop. Later phases must re-read `powercfg /getactivescheme` and record it in the gate file
(`04` §7.5). If a timing run is done under another plan, it is labelled in that gate file.
