# hev-socks5-tunnel-builds

Automated native builds of [hev-socks5-tunnel](https://github.com/heiher/hev-socks5-tunnel), based on the structure of boringssl-builds.

## Layout

```
.github/workflows/build.yml
scripts/build.sh
scripts/build.ps1
scripts/package.py
```

## Targets

- Windows: x64, x86, ARM64 (EXE, DLL, import library).
- Linux: x64, ARM64 (executable and shared libraries).
- FreeBSD: x64 (executable and shared libraries).
- Android: four upstream ABIs, AAR and sources JAR.
- Apple: upstream XCFramework containing iOS, iOS Simulator, macOS, tvOS and tvOS Simulator slices.

Apple deployment targets and slices are determined by the upstream `build-apple.sh` at the selected tag. Android sources JAR contains the Java binding and native project sources under `native/src/` (not a complete standalone native build tree). The Android AAR contains the upstream Java binding and JNI libraries, with a keep rule.

## Release

Push to main, run **Actions → Build HevSocks5Tunnel**, or wait for the daily schedule. Manual runs accept an upstream tag; otherwise the latest upstream release is selected. Scheduled runs skip an existing release. Manual and push runs replace matching assets. Releases use `hev-socks5-tunnel-<tag>` and include SHA256SUMS.txt. Enable Actions write permissions for releases.

## Local build

Linux/macOS/FreeBSD: `bash scripts/build.sh linux-x64 <commit-sha> <tag>` (use `apple` for Apple, `freebsd-x64` for FreeBSD). Requires Git, GNU make, Python 3 and native compiler; Apple requires Xcode. Android: set ANDROID_NDK_HOME, install JDK (javac and jar), then use `android` as RID. Windows: use a Visual Studio developer PowerShell with matching target architecture, clang, llvm-ar, GNU make, POSIX sh and Python on PATH:

```
./scripts/build.ps1 -Rid win-x64 -UpstreamSha <commit-sha> -UpstreamVersion <tag>
```

## Validation

This is a build automation project, not an upstream release. It has not been run on GitHub Actions here. Upstream build scripts and supported targets can change between tags. Check the workflow logs and test each artifact before consuming it. Windows needs Wintun at runtime; Linux/FreeBSD shared libraries may need loader paths configured. Review upstream and third-party licenses before redistribution.
