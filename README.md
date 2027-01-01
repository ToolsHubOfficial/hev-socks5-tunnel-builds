# HevSocks5Tunnel Builds

GitHub Actions build and release automation for [heiher/hev-socks5-tunnel](https://github.com/heiher/hev-socks5-tunnel).

## Setup

1. Create an empty GitHub repository and copy the contents of this folder into its root (including `.github`).
2. Enable Actions in repository settings. Allow the workflow's `contents: write` permission for release creation (organization policies may restrict this).
3. Open Actions → Build HevSocks5Tunnel → Run workflow. Leave tag empty for the latest upstream release, or enter an existing upstream tag.
4. The scheduled run checks daily for a new upstream release. It skips builds if the corresponding `hev-<tag>` release already exists. Manual dispatch rebuilds and replaces matching assets.

## Outputs

* Linux: static executables for the architectures listed in the upstream release's build workflow (matrix and toolchain release URL are read/used as specified in the workflow).
* Windows: x64 MSYS executable, Wintun and MSYS runtime in a ZIP, following the upstream CI approach.
* FreeBSD: x86_64 executable.
* macOS: arm64 and x86_64 executables.
* Apple: zipped HevSocks5Tunnel.xcframework, built using upstream build-apple.sh (iOS, iOS Simulator, macOS, tvOS, tvOS Simulator for 2.18.0).
* Android: AAR with four ABI shared libraries and the upstream Java JNI binding, plus a separate sources JAR containing the Java source. Native C sources are not included in the sources JAR.
* SHA256SUMS.txt for all release assets.

## Notes

The Android packaging follows upstream's manual AAR layout and JNI contract; the AAR is not published to Maven. The minimum SDK is 29, matching upstream 2.18.0. Upstream dependencies are checked out recursively at the resolved commit. The workflow uses upstream's Linux matrix and the toolchain archive date 20260823 from upstream 2.18.0; if upstream changes its workflow, toolchain or build layout, update this project accordingly. This is a build scaffold; it has not been run on GitHub-hosted runners in this environment. Review upstream licenses and redistribution requirements for all bundled components.
