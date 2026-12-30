/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at https://mozilla.org/MPL/2.0/. */

#![cfg(feature = "servo")]

use cssparser::SourceLocation;
use selectors::matching::QuirksMode;
use servo_arc::Arc;
use stylot::color::ColorComponents;
use stylot::color::convert::{ColorSpaceConversion, Rec2020};
use stylot::properties::declaration_block::parse_style_attribute;
use stylot::properties::{PropertyDeclarationBlock, PropertyId};
use stylot::shared_lock::{DeepCloneWithLock, SharedRwLock};
use stylot::stylesheets::{CssRule, CssRuleType, NestedDeclarationsRule};
use stylot::typed_om::NumericBaseType;
use stylot::values::computed::calc::{CalcPercentageLeaf, ComputedLeaf};
use stylot::values::generics::Optional;
use stylot::values::generics::calc::{CalcNode, RoundingStrategy};
use url::Url;

fn declarations(css: &str) -> PropertyDeclarationBlock {
    let url = Url::parse("about:blank").unwrap().into();
    parse_style_attribute(css, &url, None, QuirksMode::NoQuirks, CssRuleType::Style)
}

fn value(block: &PropertyDeclarationBlock, name: &str) -> String {
    let id = PropertyId::parse_enabled_for_all_content(name).unwrap();
    let mut css = String::new();
    block.property_value_to_css(&id, &mut css).unwrap();
    css
}

#[test]
fn text_clipping_and_fill_are_independent_author_preferences() {
    // Keep both process-wide preferences in this single test.
    assert!(declarations("background-clip:text; -webkit-text-fill-color:transparent").is_empty());
    static_prefs::set_pref!("layout.css.background-clip.text.enabled", true);
    assert!(declarations("-webkit-text-fill-color:transparent").is_empty());
    let block = declarations("-webkit-background-clip:text");
    assert_eq!(value(&block, "background-clip"), "text");
    let shorthand = declarations("background:text");
    assert_eq!(value(&shorthand, "background-clip"), "text");
    assert_eq!(value(&shorthand, "background-origin"), "border-box");
    assert!(declarations("background-clip:border-area text").is_empty());
    static_prefs::set_pref!("layout.css.webkit-text-fill-color.enabled", true);
    let block = declarations("background-clip:text; -webkit-text-fill-color:transparent");
    assert_eq!(block.len(), 2);
    static_prefs::set_pref!("layout.css.background-clip.text.enabled", false);
    assert!(declarations("background-clip:text").is_empty());
    assert_eq!(declarations("-webkit-text-fill-color:red").len(), 1);
    static_prefs::set_pref!("layout.css.webkit-text-fill-color.enabled", false);
}

#[test]
fn author_css_can_set_interactivity_but_not_ua_inert() {
    let block = declarations("interactivity:inert; -moz-inert:inert");
    assert_eq!(block.len(), 1);
    assert_eq!(value(&block, "interactivity"), "inert");
    assert!(PropertyId::parse_enabled_for_all_content("-moz-inert").is_err());
}

#[test]
fn rec2020_uses_display_gamma_including_extended_values() {
    // CSS Color 4, signed gamma 2.4, without clipping to the unit interval.
    let encoded = ColorComponents(0.5, -0.5, 1.25);
    let linear = Rec2020::to_linear_light(&encoded);
    assert!((linear.0 - 0.18946457).abs() < 1e-6);
    assert!((linear.1 + 0.18946457).abs() < 1e-6);
    assert!((linear.2 - 1.7083782).abs() < 1e-6);
    let result = Rec2020::to_gamma_encoded(&linear);
    assert!((result.0 - encoded.0).abs() < 1e-6);
    assert!((result.1 - encoded.1).abs() < 1e-6);
    assert!((result.2 - encoded.2).abs() < 1e-6);
}

#[test]
fn nested_declarations_clone_owns_its_block_under_the_new_lock() {
    let source = SharedRwLock::new();
    let target = SharedRwLock::new();
    let block = Arc::new(source.wrap(declarations("color:red")));
    let rule = CssRule::NestedDeclarations(Arc::new(source.wrap(NestedDeclarationsRule {
        block: block.clone(),
        source_location: SourceLocation { line: 0, column: 1 },
    })));
    let CssRule::NestedDeclarations(copy) = rule.deep_clone_with_lock(&target, &source.read())
    else {
        panic!("expected nested declarations");
    };
    let guard = target.read();
    let cloned = &copy.read_with(&guard).block;
    assert!(!Arc::ptr_eq(&block, cloned));
    assert_eq!(value(cloned.read_with(&guard), "color"), "red");
}

#[test]
fn abs_waits_for_the_percentage_basis() {
    let percent = CalcPercentageLeaf::new(-0.5, Optional::Some(NumericBaseType::Length));
    let mut expr = CalcNode::Abs(Box::new(CalcNode::Leaf(ComputedLeaf::Percentage(percent))));
    expr.simplify_and_sort();
    // A negative basis reverses the sign before abs() applies.
    let result = expr.resolve_map(|leaf| match leaf {
        ComputedLeaf::Percentage(p) => Ok(ComputedLeaf::Number(-100.0 * p.get())),
        _ => Err(()),
    });
    assert_eq!(result, Ok(ComputedLeaf::Number(50.0)));
}

#[test]
fn negating_round_keeps_the_original_step_and_strategy() {
    let number = |x| Box::new(CalcNode::Leaf(ComputedLeaf::Number(x)));
    let mut expr = CalcNode::Round {
        strategy: RoundingStrategy::Up,
        value: number(3.0),
        step: number(2.0),
    };
    expr.negate();
    assert!(matches!(expr, CalcNode::Negate(_)));
    expr.simplify_and_sort();
    assert_eq!(expr.resolve(), Ok(ComputedLeaf::Number(-4.0)));
}

#[test]
fn aliases_share_random_property_keys_but_not_occurrence_indices() {
    use stylot::values::specified::random::RandomUaIdent;
    let key = |name, index| {
        let property = PropertyId::parse_enabled_for_all_content(name).unwrap();
        RandomUaIdent::from_property_and_index((&property).into(), index, false)
    };
    let first = key("animation-delay", 1);
    assert_eq!(first, key("-webkit-animation-delay", 1));
    assert_ne!(first, key("animation-delay", 2));
    assert_ne!(first, key("animation-duration", 1));
}

#[test]
fn relative_zero_preserves_its_sign_through_nested_sign_functions() {
    use stylot::values::generics::calc::CalcNodeLeaf;
    use stylot::values::specified::calc::Leaf;
    use stylot::values::specified::length::NoCalcLength;
    for value in [-0.0_f32, 0.0] {
        let length = Leaf::Length(NoCalcLength::from_em(value));
        let sign = Leaf::sign_from(&length).unwrap();
        let nested = Leaf::sign_from(&sign).unwrap();
        assert_eq!(nested.canonical_value().unwrap().to_bits(), value.to_bits());
    }
    assert!(
        Leaf::Length(NoCalcLength::from_em(1.0))
            .canonical_value()
            .is_none()
    );
}
