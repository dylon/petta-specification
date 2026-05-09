# Implementation Notes

This repository intentionally models PeTTa as a Prolog translation semantics.
Do not replace `spec/04-translation-semantics.md` with the MeTTa HE kernel SOS:
that would erase the main semantic fact needed for PeTTa/HE difference
analysis and for alternative implementations that want to enforce PeTTa-style
bisimilarity.

The conformance suite is source-derived rather than example-derived. Examples in
`../PeTTa/examples/` are tracked by generated inventory, while normative
coverage is enforced by symbol, semantic, host-primitive, effect, profile, and
Rocq gates.
