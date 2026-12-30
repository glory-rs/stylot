# Stylot

[Stylot](https://github.com/glory-rs/stylot) is Glory's fork of
[Stylo](https://github.com/servo/stylo), Servo's CSS engine. It parses CSS,
matches selectors against a DOM tree and computes the styles used by Apace
for layout and painting. This fork targets the Servo backend.

The fork starts from [Servo af11cdb51](https://github.com/servo/stylo/commit/af11cdb514b6dd99fdcb015298853944c9b422d9)
and includes selected fixes from Mozilla and Nico Burns. The
[fork and migration notes](docs/upstream-review.md) describe those changes.

## Local development

Use Rust 1.100 or newer (edition 2024) and Python 3.11 or newer. From the
repository root, run the tests and optionally build for WebAssembly.

```sh
cargo fmt --all --check
cargo test --workspace
rustup target add wasm32-unknown-unknown
cargo build -p stylot --target wasm32-unknown-unknown
```

Run `python scripts/check_packages.py` from a clean commit to build and
verify the local Cargo archives. The script does not publish them.

## Using Stylot

The engine lives in `crates/stylot`. Support package directories omit the
`stylot-` prefix. Rust import names replace hyphens with underscores.
For a local checkout next to this repository,
Cargo aliases let existing code keep its `style` and `style_config` imports.

```toml
[dependencies]
style = { package = "stylot", path = "../stylot/crates/stylot" }
style_config = { package = "stylot-static-refs", path = "../stylot/crates/static-refs" }
style_traits = { package = "stylo_traits", version = "0.26.0" }
selectors = "0.44.0"
```

| Package | Purpose |
| --- | --- |
| [stylot](crates/stylot) | CSS parsing, cascade and computed styles |
| [stylot-atoms](crates/atoms) | Interned strings |
| [stylot-dom](crates/dom) | DOM state types |
| [stylot-malloc-size-of](crates/malloc-size-of) | Heap memory measurement |
| [stylot-servo-arc](crates/servo-arc) | Re-exports of Servo's reference-counted pointers |
| [stylot-static-refs](crates/static-refs) | Runtime preferences, including text clipping and WebKit text fill |

Use the same engine across DOM and layout adapters. Cargo's
`links = "servo_style_crate"` guard prevents two engine instances from
entering one dependency graph. Stylot uses `selectors`, `stylo_traits`,
`stylo_derive`, `to_shmem` and `to_shmem_derive` from crates.io.
The atoms, memory measurement and Arc packages re-export `stylo_atoms`,
`stylo_malloc_size_of` and `servo_arc` so the engine and `stylo_traits`
share the same types and trait implementations.

## Upstream

Servo periodically rebuilds its downstream branch on a filtered Mozilla source tree.
The [Servo sync notes](SYNCING.md) describe that process. Keep the reviewed Servo
revision and replay the remaining fork commits after checking for equivalent fixes.
The upstream-only mirror and Mozilla sync jobs are disabled on this fork.

## High-Level Documentation

- This [Mozilla Hacks article](https://hacks.mozilla.org/2017/08/inside-a-super-fast-css-engine-quantum-css-aka-stylo) contains a high-level overview of the Stylo architecture.
- There is a [chapter](https://book.servo.org/architecture/style.html) in the Servo Book (although it is a little out of date).

## License

Stylot retains Stylo’s MPL 2.0 license. The `stylot-servo-arc` and
`stylot-malloc-size-of` packages retain their MIT or Apache-2.0 terms. See the individual manifests and source headers.
