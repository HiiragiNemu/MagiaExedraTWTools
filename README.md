# Magia Exedra 台服 / 日服原版 Android 客户端

[中文下载站](https://madeinmagius-site.pages.dev/#home/tw-mumu) · [工具 v1.4.4](https://github.com/HiiragiNemu/MagiaExedraTWTools/releases/download/tw-jp-tools-v1.4.4/MagiaExedraTWJPTools-v1.4.4.zip) · [历史版本](https://github.com/HiiragiNemu/MagiaExedraTWTools/releases)

| 2026-12-09 | 原包 | 校验与教程 |
|---|---|---|
| 台服 | [1.2.3 · 26112616](https://github.com/HiiragiNemu/MagiaExedraTWTools/releases/download/v1.2.3/tw.sonet.magiaexedra-1.2.3-26112616.xapk) | [实测说明](docs/TW_CLIENT_1.2.3.zh-CN.md) · [MuMu](docs/TW_MUMU_ORIGINAL_INSTALL.zh-CN.md) · [手机](docs/TW_ANDROID_PHONE_INSTALL.zh-CN.md) |
| 日服 | [3.25.1 · 26120119](https://github.com/HiiragiNemu/MagiaExedraTWTools/releases/download/jp-v3.25.1/com.aniplex.magia.exedra.jp-3.25.1-26120119.xapk) | [校验](docs/JP_CLIENT_3.25.1_VERIFICATION.json) · [安装](docs/JP_ANDROID_INSTALL.zh-CN.md) |

两区均为原签名三分包，Android 9+、arm64-v8a。下载和安装不等于游戏登录成功。

**台服：** 12 月 9 日复测，1.2.3 在一台 MuMu 上完成 501.6 MB 资源更新并进入游戏主页。此前手动覆盖安装曾跳转 Google Play，核验记录保留了两次不同结果。复测未独立确认所用向导版本，本版经向导安装后的启动及手机运行尚未实测。请保留应用和账号资料，不要先卸载。

**日服：** 本版已核对原包及三个 APK 签名，未实测安装、启动或登录。

工具 1.4.4 更新两区清单和台服手机校验值。启动检查同时核对目标进程和前台应用，避免把商店窗口或后台进程算作游戏已启动。即使前台检查通过，也不代表已进入主页。旧工具离线清单可能过期，请同时更新工具。

TW 1.2.3 initially installed in place on MuMu using a manual split install, where launch prompted Google Play acquisition before login or content download. In a subsequent observation on 2026-12-09 on one MuMu Android emulator, 1.2.3 completed a 501.6 MB in-game resource update and reached the home screen (installer version not independently verified; both observations are retained in the verification record). The v1.4.4 wizard and phone routes have not been runtime-tested on this version. Keep existing data; do not uninstall first. JP 3.25.1 has not been tested on a device.

## Supported routes

### TW: Windows / MuMu

Requirements:

- Python 3.10 or newer;
- Android Platform Tools (`adb`);
- a 64-bit MuMu instance with ADB debugging enabled.

Run:

```text
py -3 install_tw.py
```

The wizard detects ADB devices, offers the pinned original XAPK or a local XAPK,
validates the complete three-split package, shows a summary, and installs only
after confirmation. Downloads are direct by default. An optional proxy is used
only when the operator explicitly enters one; no machine-specific proxy is
embedded in the tool.

Before downloading the pinned client, the wizard refreshes the release manifest
from this repository's `main` branch. If GitHub is temporarily unreachable it
uses the bundled hash-pinned manifest, so an existing installer archive remains
usable offline. Neither route changes Windows, emulator, VPN, DNS, WinHTTP, or
WinINET proxy settings.

The existing wizard records an installer package name. This metadata is not proof of acquisition through Google Play and does not grant an account entitlement. The manual test above did not use this wizard. The existing install operation is equivalent to:

```text
adb install-multiple -r -i com.android.vending BASE ASSET_SPLIT ABI_SPLIT
```

`-r` preserves application data. By default the installer explicitly force-stops
the package and verifies that no game process remains; it launches only when
`--launch` is requested. For an upgrade it first stores and hashes the currently
installed split APKs and writes a runnable `rollback.py` beside the backup.

Guides:

- [Windows / MuMu guide (中文)](docs/TW_MUMU_ORIGINAL_INSTALL.zh-CN.md)
- [Windows / MuMu guide (English)](docs/TW_MUMU_ORIGINAL_INSTALL.en.md)
- [Steam Windows 安装与网络准备（中文）](docs/STEAM_INSTALL.zh-CN.md)

### TW: Android 11+ phone only

No computer or emulator is required. Two documented routes are available:

1. Shizuku plus a split-APK installer that exposes the installer-package field;
2. Termux, Android Wireless debugging, `android-tools`, and the repository's
   hash-enforcing shell script.

Guides:

- [Android phone-only guide (中文)](docs/TW_ANDROID_PHONE_INSTALL.zh-CN.md)
- [Android phone-only guide (English)](docs/TW_ANDROID_PHONE_INSTALL.en.md)

Android 10 and older should use the Windows/ADB route because they do not provide
the same built-in on-device Wireless debugging flow.

## Integrity and release selection

The trusted original-client metadata is stored in
[`manifests/known-releases.json`](manifests/known-releases.json). The installer
checks the XAPK hash, package name, version, required split names, per-split
hashes, and supported ABI before installation.

Pinned TW original client (JP package and hashes are in the separate guide):

- package: `tw.sonet.magiaexedra`
- version: `1.2.3` (`26112616`)
- XAPK SHA-256:
  `2d67a240a452518e4bf9f8b33120a0edaad0f9752b1c2204c2726c36e410c447`

Check the online release manifest without ADB or an XAPK download:

```text
py -3 tools/tw_original_installer.py --check-release
```

Download, verify, and install the selected release non-interactively:

```text
py -3 tools/tw_original_installer.py --download-latest --serial YOUR_ADB_SERIAL
```

Use `--no-refresh-release-manifest` only when deliberately operating from the
bundled manifest. In-game asset downloads shown after launch are separate from
the Android XAPK version and do not by themselves mean the installer is stale.

## Update safety and rollback

- Fresh install: rollback removes only the installed package.
- Upgrade: rollback verifies both version drift and backup hashes before
  restoring the previous split set.
- The tool never backs up or reads game-account credentials.
- The tool does not write Windows system proxy, WinHTTP, DNS, routes, firewall,
  VPN, or TUN configuration.
- The game remains stopped after installation so the operator controls first
  launch.

## Development verification

```text
py -3 -m pytest -q
```

The test suite uses temporary fixtures and fake ADB runners. It does not modify a
real emulator or phone.

## License

[MIT](LICENSE)

## Download website

The dependency-free Chinese download site is built from the same pinned release manifest.
See [Cloudflare build and deployment](docs/CLOUDFLARE_SITE.zh-CN.md).
