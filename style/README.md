# Stylot

The [Glory fork](https://github.com/glory-rs/stylot) of
[Servo's Stylo CSS engine](https://github.com/servo/stylo), using
[rust-cssparser](https://github.com/servo/rust-cssparser) for parsing.

The Cargo package is `stylot` and the Rust library is `style`. Use the corresponding
`stylot-*` packages for shared DOM, selector, atom and preference types.
Keep the engine and its consumers on the same package family.

See the [fork notes](https://github.com/glory-rs/stylot/blob/main/docs/upstream-review.md)
and [Servo style architecture](https://book.servo.org/architecture/style.html).
