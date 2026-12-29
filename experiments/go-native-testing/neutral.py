"""Run a pinned image without showing this host's names.

An overlay mount shows the container store's path, and so the host user name, in
/proc/self/mountinfo. Podman also copies host names into /etc/hosts. Copy the image to
a neutral folder instead and run it from there.

One copy serves every container whose caller names the same parent folder. It takes about
850 MB for the Go image. Delete the parent folder after its last container has stopped.
Keep this file identical in the two repositories that use it.
"""
import atexit
import fcntl
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import tempfile
import uuid

POD = ["podman", "--remote=false"]
_private = {}


class UnusableImage(RuntimeError):
    """The shared copy is incomplete or was altered. Stop its containers, then delete its folder."""


def host_names():
    """This host's own names, which no container or applicant may see."""
    names = {getpass.getuser(), socket.gethostname(), str(Path.home())}
    if any(len(name) < 3 or name in {"tmp", "work", "home", "localhost", "applicant"} for name in names):
        raise ValueError("a host user or host name is too short or common to search for")
    return names


def rootfs(image, parent):
    if not re.fullmatch(r"(?:[a-z0-9./:_-]+@sha256:)?[0-9a-f]{64}", image) or image.startswith("-"):
        raise ValueError("need a verified image digest")
    return Path(parent) / ("rootfs-" + image[-64:])


def _private_parent(parent):
    """Check the host-owned directory before even opening a lock or discarding partials."""
    parent = Path(parent)
    info = parent.stat()
    if (not parent.is_dir() or parent != parent.resolve(strict=True) or
            info.st_uid != os.geteuid() or info.st_mode & 0o077 or
            any(c in str(parent) for c in ":,\r\n")):
        raise ValueError("need a private canonical image directory")
    if any(name in str(parent) for name in host_names()):
        raise ValueError("the image folder path shows a host name")
    return parent


def fingerprint(target):
    """Identity and change time of every entry, and the image environment.

    An unprivileged process cannot set a change time, so any later write, replacement,
    permission change, addition or removal shows. Much cheaper than reading 850 MB.
    """
    digest = hashlib.sha256(target.with_suffix(".env").read_bytes())

    def record(path):
        s = os.lstat(path)
        digest.update(repr((str(path), s.st_mode, s.st_size, s.st_ino, s.st_nlink, s.st_uid, s.st_gid,
                            s.st_ctime_ns)).encode())

    record(target)
    for top, folders, files in os.walk(target, onerror=_raise):
        folders.sort()
        for name in sorted(folders + files):
            record(os.path.join(top, name))
    return digest.hexdigest()


def _raise(error):
    raise error


def unpack(image, parent):
    """Make or reuse the copy. Call before every container.

    A kernel lock admits one caller at a time and ends with its process. The holder
    therefore knows that anything unfinished here belongs to a caller that died.
    """
    target = rootfs(image, _private_parent(parent))
    seal = target.with_suffix(".seal")
    label = "kiln.unpack=" + hashlib.sha256(str(target).encode()).hexdigest()[:16]
    with target.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        _discard(label, target)
        if not target.exists():
            _copy(image, target, seal, label)
        try:
            intact = seal.read_text() == fingerprint(target)
        except (OSError, UnicodeError):
            intact = False
        if not intact:
            raise UnusableImage(f"altered or incomplete copy: {target.name}")
    return target


def _discard(label, target):
    """Remove what a dead caller left. Only the lock holder may call this."""
    left = subprocess.check_output([*POD, "ps", "--all", "--quiet", "--filter", "label=" + label],
                                   text=True, timeout=60).split()
    if left:
        subprocess.run([*POD, "rm", "--force", "--ignore", *left], check=True, capture_output=True, timeout=60)
    for partial in target.parent.glob(target.name + ".partial-*"):
        shutil.rmtree(partial)


def _image_environment(image):
    """Podman imports host values for bare keys and wildcards in an env file."""
    env = subprocess.check_output([*POD, "image", "inspect", "--format", "{{json .Config.Env}}", "--", image],
                                  text=True, timeout=30)
    entries = json.loads(env)
    if entries is None:
        return ""
    if not isinstance(entries, list) or not all(
            isinstance(line, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=[^\r\n\x00]*", line)
            for line in entries):
        raise ValueError("image environment requires explicit single-line assignments")
    return "".join(line + "\n" for line in entries)


def _copy(image, target, seal, label):
    partial = target.with_name(f"{target.name}.partial-{uuid.uuid4().hex}")
    try:
        env = _image_environment(image)
        name = subprocess.check_output([*POD, "create", "--pull=never", "--network=none", "--label", label,
                                        image, "true"], text=True, timeout=60).strip()
        partial.mkdir()
        partial.chmod(0o755)
        with subprocess.Popen([*POD, "export", name], stdout=subprocess.PIPE) as export:
            try:
                # A fixed mask keeps files readable when a grader runs under another UID.
                subprocess.run(["tar", "-x", "--no-same-owner", "-C", str(partial)], stdin=export.stdout,
                               check=True, timeout=600, umask=0o022)
                export.wait(timeout=30)
            finally:
                # Popen.__exit__ waits indefinitely if tar stops before the exporter.
                if export.poll() is None:
                    export.kill()
        if export.returncode:
            raise RuntimeError("image export failed")
        # Podman adds these itself when they are missing, which would alter the shared copy.
        for folder in ("work", "run"):
            (partial / folder).mkdir(exist_ok=True)
        for file in ("etc/hosts", "etc/hostname", "etc/resolv.conf", "etc/mtab", "run/.containerenv"):
            (partial / file).unlink(missing_ok=True)
        (partial / "etc/mtab").symlink_to("/proc/mounts")
        for file, text in (("etc/hosts", "127.0.0.1 localhost\n"), ("etc/hostname", ""), ("etc/resolv.conf", ""),
                           ("run/.containerenv", "")):
            (partial / file).write_text(text)
            (partial / file).chmod(0o644)
        with (partial / "etc/passwd").open("a") as users:
            users.write(f"applicant:x:{os.getuid()}:{os.getgid()}::/tmp:/bin/sh\n")
        target.with_suffix(".env").write_text(env)
        seal.unlink(missing_ok=True)
        partial.rename(target)
        seal.write_text(fingerprint(target))  # last, so a copy without a seal is incomplete
    finally:
        _discard(label, target)


def options(image, parent):
    """Podman run options that hide host details. End the options with run_from()."""
    return ["--no-hosts", "--passwd=false", "--hostname=applicant", "--security-opt=mask=/etc/resolv.conf",
            "--env-file=" + str(rootfs(image, parent).with_suffix(".env"))]


def run_from(image, parent):
    """Takes the place of the image name. Podman refuses to start if the copy is missing."""
    return ["--rootfs", str(rootfs(image, parent))]


def shared_folder():
    """Parent folder for the graders: KILN_ROOTS if the host sets it, else one per process."""
    chosen = os.environ.get("KILN_ROOTS")
    if chosen:
        parent = Path(chosen).resolve(strict=True)
    else:
        if os.getpid() not in _private:
            folder = tempfile.TemporaryDirectory(prefix="kiln-roots-")
            _private[os.getpid()] = folder
            atexit.register(folder.cleanup)
        parent = Path(_private[os.getpid()].name).resolve()
    return _private_parent(parent)
