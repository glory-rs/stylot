"""Build the Stylot archives and check their normalized manifests and Git origin."""

import json
from pathlib import Path
import subprocess
import tarfile
import tomllib


ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "https://github.com/glory-rs/stylot"
# Dependencies come before their consumers.
PACKAGES = (
    "stylot-servo-arc",
    "stylot-atoms",
    "stylot-static-refs",
    "stylot-malloc-size-of",
    "stylot-dom",
    "stylot",
)
SERVO_CRATES = {
    "selectors", "servo_arc", "stylo_atoms", "stylo_derive", "stylo_malloc_size_of",
    "stylo_traits", "to_shmem", "to_shmem_derive",
}
CRATES_IO = "registry+https://github.com/rust-lang/crates.io-index"
SECTIONS = {None: "dependencies", "build": "build-dependencies", "dev": "dev-dependencies"}


def output(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True, encoding="utf-8").strip()


def main():
    head = output("git", "rev-parse", "HEAD")
    metadata = json.loads(output("cargo", "metadata", "--no-deps", "--format-version", "1"))
    packages = {p["name"]: p for p in metadata["packages"]}
    if packages.keys() != set(PACKAGES):
        raise SystemExit(f"Unexpected package set: {packages.keys() ^ set(PACKAGES)}")
    directory = Path(metadata["target_directory"]) / "package"
    subprocess.run(["cargo", "package", "--workspace"], cwd=ROOT, check=True)
    checked = set()
    servo_crates = set()
    for name in PACKAGES:
        lib = name.replace("-", "_")
        package = packages[name]
        stem = f"{name}-{package['version']}"
        with tarfile.open(directory / f"{stem}.crate") as archive:
            vcs = json.load(archive.extractfile(f"{stem}/.cargo_vcs_info.json"))
            manifest = tomllib.load(archive.extractfile(f"{stem}/Cargo.toml"))
        if vcs["git"]["sha1"] != head or vcs["git"].get("dirty"):
            raise SystemExit(f"{name} was not packaged from clean HEAD")
        if manifest["package"]["repository"] != REPOSITORY or manifest["lib"]["name"] != lib:
            raise SystemExit(f"{name} has unexpected repository or library metadata")
        expected_path = "crates/" + name.removeprefix("stylot-")
        if vcs["path_in_vcs"] != expected_path:
            raise SystemExit(f"{name} must live under {expected_path}")
        if manifest["package"]["edition"] != "2024" or manifest["package"]["rust-version"] != "1.100":
            raise SystemExit(f"{name} must use edition 2024 and Rust 1.100")
        if name == "stylot":
            if manifest["package"].get("links") != "servo_style_crate":
                raise SystemExit("The single-engine Cargo links guard is missing")
            local = {dep["name"] for dep in package["dependencies"] if dep.get("path")}
            if local != checked:
                raise SystemExit(f"Engine support package mismatch: {local ^ checked}")
        for dep in package["dependencies"]:
            target = dep["name"]
            if not dep.get("path"):
                if dep["source"] != CRATES_IO or target in packages or target.startswith("stylot-"):
                    raise SystemExit(f"{name} has an unexpected external source for {target}")
                if target in SERVO_CRATES:
                    servo_crates.add(target)
                continue
            if target not in checked:
                raise SystemExit(f"{name} depends on an unknown or later package: {target}")
            section = SECTIONS[dep["kind"]]
            key = dep["rename"] or target
            entry = manifest[section][key]
            if (
                entry.get("package", key) != target
                or entry["version"] != "=" + packages[target]["version"]
            ):
                raise SystemExit(f"{name} lost its exact dependency on {target}")
        checked.add(name)
        print(f"Verified {stem} ({lib}) at {head[:12]}")
    if servo_crates != SERVO_CRATES:
        raise SystemExit(f"Missing Servo dependencies from crates.io: {SERVO_CRATES - servo_crates}")


if __name__ == "__main__":
    main()
