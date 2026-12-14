"""Verify Ari inputs and prepare Chewing sources for an offline build."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def verify(path, digest, size=None):
    if not path.is_file() or path.is_symlink():
        raise SystemExit(f"Missing or invalid input: {path.name}")
    if size is not None and path.stat().st_size != size:
        raise SystemExit(f"Size mismatch: {path.name}")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise SystemExit(f"SHA256 mismatch: {path.name}")


def source_digest(root):
    """Also works in release archives without Git history."""
    digest = hashlib.sha256()
    for folder in ("src", "scripts", "test", "data"):
        for path in sorted((root / folder).rglob("*")):
            if path.is_symlink():
                raise SystemExit(f"Unexpected symlink: {path.name}")
            if path.is_file() and "__pycache__" not in path.parts:
                digest.update(path.relative_to(root).as_posix().encode() + b"\0")
                with path.open("rb") as stream:
                    digest.update(hashlib.file_digest(stream, "sha256").digest())
    return digest.hexdigest()


def archive(cache, name, spec, offline):
    path = cache / f"{name}-{spec['sha256']}.tar"
    if not offline and not path.exists():
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            download = Path(tmp) / name
            subprocess.run([
                "curl", "-fsSL", "--retry", "3", "--proto", "=https",
                "--max-filesize", str(spec["bytes"]), "-o", download, spec["url"],
            ], check=True)
            verify(download, spec["sha256"], spec["bytes"])
            download.replace(path)
    verify(path, spec["sha256"], spec["bytes"])
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for verified sources")
    parser.add_argument("--cache", type=Path, default=ROOT / "out/cache")
    parser.add_argument("--offline", action="store_true", help="use cached downloads and Cargo crates")
    args = parser.parse_args()
    lock = json.loads((ROOT / "flatpak/dependencies.lock").read_text())
    if lock["schema"] != 2:
        parser.error("Unsupported lock schema")
    if args.output.exists() or args.output.is_symlink():
        parser.error("Output already exists")
    cargo_patch = ROOT / "patches" / "libchewing-cargo.patch"
    verify(cargo_patch, lock["cargo"]["patch_sha256"])
    args.cache.mkdir(parents=True, exist_ok=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        stage = Path(tmp) / "sources"
        ari = lock["ari"]
        commit = ari["commit"]
        url = f"https://codeload.github.com/kaiyasi/Ari-IME/tar.gz/{commit}"
        source = archive(args.cache, "ari", {**ari, "url": url}, args.offline)
        target = stage / "ari"
        target.mkdir(parents=True)
        paths = ("CMakeLists.txt", "LICENSE", "LICENSING.md", "licenses/legacy/GPL-3.0.txt",
                 "src", "scripts", "test", "data")
        subprocess.run(["tar", "-xf", source, "-C", target, "--strip-components=1",
                        "--no-same-owner", *[f"Ari-IME-{commit}/{p}" for p in paths]], check=True)
        for name, digest in ari["files"].items():
            verify(target / name, digest)
        if source_digest(target) != ari["source_sha256"]:
            parser.error("Ari sources differ from " + commit)
        for name, spec in lock["archives"].items():
            source = archive(args.cache, name, spec, args.offline)
            target = stage / name
            target.mkdir(parents=True)
            subprocess.run(["tar", "-xf", source, "-C", target, "--strip-components=1",
                            "--no-same-owner"], check=True)
        lib = stage / "libchewing"
        for name, digest in lock["chewing_data"].items():
            verify(lib / name, digest)
        verify(lib / "Cargo.lock", lock["cargo"]["original_sha256"])
        subprocess.run(["patch", "--batch", "--fuzz=0", "-p1", "-i",
                        cargo_patch], cwd=lib, check=True)
        verify(lib / "Cargo.lock", lock["cargo"]["patched_sha256"])
        command = ["cargo", "vendor", "--locked", "--versioned-dirs"]
        if args.offline:
            command.append("--offline")
        config = subprocess.check_output(command, cwd=lib)
        (lib / ".cargo").mkdir(exist_ok=True)
        (lib / ".cargo/config.toml").write_bytes(config)
        stage.rename(args.output)
    print("Verified Ari inputs, libchewing data, Corrosion and locked Cargo sources.")


if __name__ == "__main__":
    main()
