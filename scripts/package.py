#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, os, platform, shutil, subprocess, tempfile, zipfile
from pathlib import Path

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    a = argparse.ArgumentParser()
    for name in ("source", "output"):
        a.add_argument("--"+name, type=Path, required=True)
    for name in ("rid", "sha", "tag"):
        a.add_argument("--"+name, required=True)
    a.add_argument("--apple", action="store_true")
    a.add_argument("--android", action="store_true")
    a.add_argument("--extra", type=Path)
    x = a.parse_args()
    src, out = x.source.resolve(), x.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    name = "hev-socks5-tunnel-"+x.rid
    if x.android:
        # Build a self-contained AAR from the upstream NDK output and Java binding.
        java = src/"android/hev/htproxy/TProxyService.java"
        if not java.is_file(): raise FileNotFoundError(java)
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp); classes = t/"classes"; classes.mkdir()
            subprocess.run(["javac", "-source", "8", "-target", "8", "-d", str(classes), str(java)], check=True)
            subprocess.run(["jar", "cf", str(t/"classes.jar"), "-C", str(classes), "."], check=True)
            abis = ["armeabi-v7a", "arm64-v8a", "x86", "x86_64"]
            aar = out/"hev-socks5-tunnel.aar"
            with zipfile.ZipFile(aar, "w", zipfile.ZIP_DEFLATED) as z:
                z.write(t/"classes.jar", "classes.jar")
                z.writestr("AndroidManifest.xml", '<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="hev.htproxy"><uses-sdk android:minSdkVersion="29"/></manifest>')
                z.writestr("proguard.txt", "-keep class hev.htproxy.TProxyService { *; }\n")
                for abi in abis:
                    lib = src/"libs"/abi/"libhev-socks5-tunnel.so"
                    if not lib.is_file(): raise FileNotFoundError(lib)
                    z.write(lib, "jni/"+abi+"/"+lib.name)
            with zipfile.ZipFile(out/"hev-socks5-tunnel-sources.jar", "w", zipfile.ZIP_DEFLATED) as z:
                z.write(java, "hev/htproxy/TProxyService.java")
                # Native sources are included as a separate resource tree.
                for f in sorted((src/"src").rglob("*")):
                    if f.is_file(): z.write(f, "native/src/"+f.relative_to(src/"src").as_posix())
        return
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp)/name; dest.mkdir()
        if x.apple:
            xc = src/"HevSocks5Tunnel.xcframework"
            if not xc.is_dir(): raise FileNotFoundError(xc)
            shutil.copytree(xc, dest/xc.name)
        else:
            libdir = dest/"lib"; libdir.mkdir()
            if x.rid.startswith("win-"):
                files = [src/"bin/hev-socks5-tunnel.dll", src/"bin/hev-socks5-tunnel.dll.lib"]
            else:
                files = [src/"bin/libhev-socks5-tunnel.so"]
                for part in ("yaml", "lwip", "hev-task-system"):
                    files.extend((src/"third-part"/part/"bin").glob("*.so*"))
                if not all(f.is_file() for f in files): raise FileNotFoundError(str(files))
            for f in files: shutil.copy2(f, libdir/f.name)
            exe = x.extra or src.parent/"build"/x.rid/"hev-socks5-tunnel"
            (dest/"bin").mkdir()
            shutil.copy2(exe, dest/"bin"/exe.name)
            (dest/"include").mkdir()
            shutil.copy2(src/"src/hev-main.h", dest/"include/hev-main.h")
        if (src/"LICENSE").is_file(): shutil.copy2(src/"LICENSE", dest/"LICENSE")
        meta = dict(project="hev-socks5-tunnel", upstream_repository="https://github.com/heiher/hev-socks5-tunnel", upstream_version=x.tag, upstream_commit=x.sha, rid=x.rid, built_on=platform.platform())
        meta["files"] = [{"path": f.relative_to(dest).as_posix(), "sha256":digest(f)} for f in sorted(dest.rglob("*")) if f.is_file()]
        (dest/"build-info.json").write_text(json.dumps(meta, indent=2)+"\n")
        with zipfile.ZipFile(out/(name+".zip"), "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(dest.rglob("*")):
                if f.is_file(): z.write(f, f.relative_to(dest).as_posix())
if __name__ == "__main__": main()
