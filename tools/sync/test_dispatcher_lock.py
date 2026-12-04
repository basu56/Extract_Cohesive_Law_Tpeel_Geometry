#!/usr/bin/env python3
"""R5 step 1 (D43) test of the dispatcher lock.

Starts tools/sync/dispatcher.sh against a throwaway git repo and state dir, with a fake agent
(a shell script that ignores its arguments and sleeps), kills the dispatcher, and checks that
  (a) the fake agent is still running,
  (b) the agent does not hold the lock file descriptor,
  (c) a second dispatcher (--once) acquires the lock.
Run on the dispatcher host (login node; light): python3 tools/sync/test_dispatcher_lock.py
Exit code 0 = PASS.
"""
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DISP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "dispatcher.sh")


def sh(*args, **kw):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, **kw)


def lock_holders(lock):
    out = []
    for p in os.listdir("/proc"):
        if not p.isdigit():
            continue
        try:
            for fd in os.listdir(f"/proc/{p}/fd"):
                if os.readlink(f"/proc/{p}/fd/{fd}") == lock:
                    out.append(int(p))
                    break
        except OSError:
            continue
    return out


def main():
    tmp = tempfile.mkdtemp(prefix="r5_locktest_")
    origin, repo, state = (os.path.join(tmp, x) for x in ("origin.git", "repo", "state"))
    sh("git", "init", "-q", "--bare", origin)
    sh("git", "clone", "-q", origin, repo)
    sh("git", "checkout", "-q", "-b", "main", cwd=repo)
    os.makedirs(os.path.join(repo, "docs/requests"))
    with open(os.path.join(repo, "docs/requests/FAKE.md"), "w") as f:
        f.write("fake request\n")
    with open(os.path.join(repo, "docs/requests/QUEUE.tsv"), "w") as f:
        f.write("id\tkind\tjob\treq\tdec\nt1\tmaint\t-\tdocs/requests/FAKE.md\t-\n")
    sh("git", "add", "-A", cwd=repo)
    sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init", cwd=repo)
    sh("git", "push", "-q", "origin", "main", cwd=repo)
    fake = os.path.join(tmp, "fakeagent")
    with open(fake, "w") as f:
        f.write("#!/bin/sh\nexec sleep 120\n")
    os.chmod(fake, 0o755)
    env = dict(os.environ, TSLID_REPO=repo, TSLID_DISPATCH_STATE=state,
               TSLID_DISPATCH_INTERVAL="600", TSLID_CLAUDE=fake, TSLID_CLAUDE_FLAGS="",
               TSLID_DISPATCH_HOST=socket.gethostname().split(".")[0])
    lock = os.path.join(state, "lock")
    d1 = subprocess.Popen(["bash", DISP], env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, universal_newlines=True, start_new_session=True)
    runf = os.path.join(state, "run.maint")
    for _ in range(60):
        if os.path.exists(runf) and open(runf).read().strip():
            break
        time.sleep(0.5)
    else:
        print("FAIL: fake agent was not launched"); d1.kill(); return 1
    child = int(open(runf).read())
    time.sleep(1)
    print(f"tmp dir {tmp}")
    print(f"dispatcher 1 pid {d1.pid}; fake agent pid {child}")
    print(f"lock holders while dispatcher 1 runs: {lock_holders(lock)}")
    os.kill(d1.pid, signal.SIGTERM)      # like Ctrl-c / kill of the dispatcher itself
    d1.wait(timeout=10)
    time.sleep(1)
    holders = lock_holders(lock)
    child_alive = os.path.exists(f"/proc/{child}")
    print(f"after killing dispatcher 1: fake agent alive = {child_alive}; lock holders = {holders}")
    d2 = subprocess.run(["bash", DISP, "--once"], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=60)
    print(f"dispatcher 2 (--once) exit {d2.returncode}")
    print("  " + (d2.stdout + d2.stderr).strip().replace("\n", "\n  "))
    got_lock = d2.returncode == 0 and "another dispatcher holds" not in d2.stderr
    try:
        os.kill(child, signal.SIGTERM)
    except ProcessLookupError:
        pass
    # leftover orphan sleeps of dispatcher 1 (if any) belong to this test only
    ok = child_alive and child not in holders and got_lock
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
