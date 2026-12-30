# Stylot

[Stylot](https://github.com/glory-rs/stylot) is Glory's fork of
[Servo's Stylo CSS engine](https://github.com/servo/stylo). It parses CSS,
matches selectors and computes styles for Apace using the Servo backend.

The package and Rust library are both named `stylot`. Existing consumers
can use the Cargo alias `style`. Preferences live in `stylot-static-refs`.
Use the same `selectors` and `stylo_traits` crates from crates.io as the engine.

Building requires Rust 1.100 or newer (edition 2024) and Python 3.11 or newer.
See the [workspace guide](https://github.com/glory-rs/stylot#using-stylot)
and [fork history](https://github.com/glory-rs/stylot/blob/main/docs/upstream-review.md).
