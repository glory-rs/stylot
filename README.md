# Stylot

Stylot is Glory's fork of [Servo's Stylo CSS engine](https://github.com/servo/stylo).
The initial development baseline is [Servo af11cdb51](https://github.com/servo/stylo/commit/af11cdb514b6dd99fdcb015298853944c9b422d9)
with selected fixes from Mozilla and Nico Burns. The Servo backend is the target of this fork.
The package versions in this checkout are candidates for local testing.

See the [fork comparison and migration notes](docs/upstream-review.md) for the history of
`glory-release`, the additional patches, and the API changes to account for in Apace.

## Building and testing

Run these commands from the repository root with Rust stable and Python 3.11 or newer.
The last command builds and inspects local Cargo archives from a clean Git checkout.
It does not publish anything.

```sh
cargo fmt --all --check
cargo test --workspace
cargo build -p stylot --target wasm32-unknown-unknown
python scripts/check_packages.py
```

## Using the fork

Keep the existing Rust import names. For a local consumer next to this checkout,
the engine and preferences can be selected together as follows.

```toml
[dependencies]
style = { package = "stylot", path = "../stylot/style" }
style_config = { package = "stylot-static-prefs", path = "../stylot/stylo_static_prefs" }
```

Replace all direct engine dependencies together, including those in DOM and layout
adapters. The workspace keeps the original `links = "servo_style_crate"` guard to prevent
two engine instances from entering one dependency graph. Both text clipping and
WebKit text fill remain opt-in via the same preference keys used by Apace.

| Directory | Cargo package | Rust library |
| --- | --- | --- |
| style | stylot | style |
| style_traits | stylot-traits | style_traits |
| stylo_atoms | stylot-atoms | stylo_atoms |
| stylo_dom | stylot-dom | stylo_dom |
| stylo_static_prefs | stylot-static-prefs | stylo_static_prefs |
| style_derive | stylot-derive | stylo_derive |
| selectors | stylot-selectors | selectors |
| malloc_size_of | stylot-malloc-size-of | stylo_malloc_size_of |
| servo_arc | stylot-servo-arc | servo_arc |
| to_shmem | stylot-to-shmem | to_shmem |
| to_shmem_derive | stylot-to-shmem-derive | to_shmem_derive |

## Upstream

Servo periodically rebuilds its downstream branch on a filtered Mozilla source tree.
The [Servo sync notes](SYNCING.md) describe that process. Keep the reviewed Servo
revision and replay the remaining fork commits after checking for equivalent fixes.
The upstream-only mirror and Mozilla sync jobs are disabled on this fork.

## High-Level Documentation

- This [Mozilla Hacks article](https://hacks.mozilla.org/2017/08/inside-a-super-fast-css-engine-quantum-css-aka-stylo) contains a high-level overview of the Stylo architecture.
- There is a [chapter](https://book.servo.org/architecture/style.html) in the Servo Book (although it is a little out of date).

## License

Stylo is licensed under MPL 2.0. The `servo_arc` and `malloc_size_of` packages
retain their MIT or Apache-2.0 terms. See the individual manifests and source headers.
