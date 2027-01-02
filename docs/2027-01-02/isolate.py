# SPDX-License-Identifier: Apache-2.0
# SPDX-License-Identifier: Apache-2.0
"""Optional Linux audit. Requires bubblewrap, libseccomp.so.2 and /usr/bin/python3."""
import ctypes as c
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
DENY = ("socket socketpair connect accept accept4 bind listen sendto sendmsg sendmmsg "
        "recvfrom recvmsg recvmmsg getsockopt setsockopt shutdown getpeername getsockname "
        "io_uring_setup io_uring_enter io_uring_register")
PROBE = """
import errno, os, socket, subprocess, sys
for family in (socket.AF_INET, socket.AF_INET6, socket.AF_UNIX):
    try:
        socket.socket(family)
    except OSError as error:
        if error.errno != errno.EPERM: raise
    else:
        raise SystemExit("network isolation failed")
try:
    open("/src/.write-probe", "xb")
except OSError as error:
    if error.errno not in (errno.EROFS, errno.EACCES): raise
else:
    raise SystemExit("package directory is writable")
if len(sys.argv) == 1:
    subprocess.run([sys.executable, "-ISB", "-c", sys.stdin.read(), "child"], check=True)
print(sys.version.split()[0], sorted(os.listdir("/src")))
"""


def rules(out):
    lib = c.CDLL("libseccomp.so.2")
    lib.seccomp_init.restype = c.c_void_p
    ctx = c.c_void_p(lib.seccomp_init(0x7fff0000))  # SCMP_ACT_ALLOW
    if not ctx:
        raise RuntimeError("cannot initialize seccomp")
    try:
        for syscall in DENY.split():
            nr = lib.seccomp_syscall_resolve_name(syscall.encode())
            if nr < 0 or lib.seccomp_rule_add(ctx, 0x50001, nr, 0):  # ERRNO(EPERM)
                raise RuntimeError("cannot block " + syscall)
        if lib.seccomp_export_bpf(ctx, out.fileno()):
            raise RuntimeError("cannot export filter")
        out.seek(0)
    finally:
        lib.seccomp_release(ctx)


def sandbox(directory, *args, data=b""):
    cmd = ["bwrap", "--die-with-parent", "--new-session", "--clearenv",
           "--setenv", "PATH", "/usr/bin", "--setenv", "LANG", "C.UTF-8",
           "--setenv", "HOME", "/tmp", "--tmpfs", "/tmp", "--dev", "/dev"]
    for libdir in ["/usr", "/lib", "/lib64"]:
        if Path(libdir).is_dir():
            cmd += ["--ro-bind", libdir, libdir]
    cmd += ["--ro-bind", str(directory), "/src", "--chdir", "/src"]
    with tempfile.TemporaryFile() as fp:
        rules(fp)
        cmd += ["--seccomp", str(fp.fileno()), "--", "/usr/bin/python3", "-ISB", *args]
        return subprocess.run(cmd, input=data, stdout=subprocess.PIPE, check=True,
                              pass_fds=(fp.fileno(),), timeout=240).stdout


expected = {
    (): 'A  ready/current\nA  reply lost\nB  replay/committed\nB  replay/committed\nWrites 1\n',
    ('--changed',): 'A  no commit\nB  hold/input\nWrites 0\n',
    ('--revoked',): 'A  ready/current\nA  reply lost\nB  unavailable\nWrites 1\n'
}

# Linux-only network isolation. The portable verifier does not need these tools.
if __name__ == "__main__":
    import os
    import sys
    if sys.argv[1:] != ["--inside"]:
        if sys.argv[1:]:
            sys.exit("Usage: python3 -ISB isolate.py")
        os.execvp("unshare", ["unshare", "--user", "--map-current-user", "--net", "--",
                              "/usr/bin/python3", "-ISB", str(ROOT / "isolate.py"), "--inside"])
    devices = [row.split(":")[0].strip() for row in Path("/proc/net/dev").read_text().splitlines()[2:]]
    if devices != ["lo"] or Path("/proc/net/route").read_text().splitlines()[1:]:
        sys.exit("Expected an isolated network namespace without external routes")
    proof = sandbox(ROOT, "-c", PROBE, data=PROBE.encode())
    if len(proof.splitlines()) != 2:
        sys.exit("Parent and child isolation probe failed")
    print("PASS  Network namespace, no routes, IPv4, IPv6 and Unix sockets denied in both processes. Read-only input.")
    print(sandbox(ROOT, "verify.py").decode().strip())
    with tempfile.TemporaryDirectory() as tmp:
        only = Path(tmp)
        shutil.copyfile(ROOT / "handoff.py", only / "handoff.py")
        if sandbox(only, "-c", PROBE, data=PROBE.encode()).count(b"['handoff.py']") != 2:
            sys.exit("Unexpected inputs for handoff.py")
        for flags, answer in expected.items():
            if sandbox(only, "handoff.py", *flags) != answer.encode():
                sys.exit("Standalone handoff mismatch")
    print("PASS  Three modes with only handoff.py mounted.")
