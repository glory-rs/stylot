"""Build the Stylot archives and check their normalized manifests and Git origin."""

import json
from pathlib import Path
import subprocess
import tarfile
import tomllib


ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "https://github.com/glory-rs/stylot"
# The package name can change independently of the library name used in Rust.
LIBRARIES = {
    "stylot-servo-arc": "servo_arc",
    "stylot-atoms": "stylo_atoms",
    "stylot-derive": "stylo_derive",
    "stylot-static-prefs": "stylo_static_prefs",
    "stylot-to-shmem-derive": "to_shmem_derive",
    "stylot-to-shmem": "to_shmem",
    "stylot-selectors": "selectors",
    "stylot-malloc-size-of": "stylo_malloc_size_of",
    "stylot-dom": "stylo_dom",
    "stylot-traits": "style_traits",
    "stylot": "style",
}
ENGINE_PACKAGES = set(LIBRARIES) | set(LIBRARIES.values()) | {"stylo", "stylo_traits"}
SECTIONS = {None: "dependencies", "build": "build-dependencies", "dev": "dev-dependencies"}


def output(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True, encoding="utf-8").strip()


def main():
    head = output("git", "rev-parse", "HEAD")
    metadata = json.loads(output("cargo", "metadata", "--no-deps", "--format-version", "1"))
    packages = {p["name"]: p for p in metadata["packages"]}
    if packages.keys() != LIBRARIES.keys():
        raise SystemExit(f"Unexpected package set: {packages.keys() ^ LIBRARIES.keys()}")
    directory = Path(metadata["target_directory"]) / "package"
    subprocess.run(["cargo", "package", "--workspace"], cwd=ROOT, check=True)
    checked = set()
    for name, lib in LIBRARIES.items():
        package = packages[name]
        stem = f"{name}-{package['version']}"
        with tarfile.open(directory / f"{stem}.crate") as archive:
            vcs = json.load(archive.extractfile(f"{stem}/.cargo_vcs_info.json"))
            manifest = tomllib.load(archive.extractfile(f"{stem}/Cargo.toml"))
        if vcs["git"]["sha1"] != head or vcs["git"].get("dirty"):
            raise SystemExit(f"{name} was not packaged from clean HEAD")
        if manifest["package"]["repository"] != REPOSITORY or manifest["lib"]["name"] != lib:
            raise SystemExit(f"{name} has unexpected repository or library metadata")
        if name == "stylot":
            if manifest["package"].get("links") != "servo_style_crate":
                raise SystemExit("The single-engine Cargo links guard is missing")
            local = {dep["name"] for dep in package["dependencies"] if dep.get("path")}
            if local != checked:
                raise SystemExit(f"Engine support package mismatch: {local ^ checked}")
        for dep in package["dependencies"]:
            if not dep.get("path"):
                if (dep.get("source") or "").startswith("git+") or dep["name"] in ENGINE_PACKAGES:
                    raise SystemExit(f"{name} has an unexpected external source for {dep['name']}")
                continue
            target = dep["name"]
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


if __name__ == "__main__":
    main()
