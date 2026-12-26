# Scratch review: public catalogue labels

This is an isolated source review of the existing public Omeka S fork.
The application, configuration, permissions, dependency graph, default branch
and upstream are unchanged. This review is not a feature patch, runtime
acceptance result, or source extraction/adoption permission.

## Exact reviewed owners

The base commit and verified Git blob identifiers are in [PINS.json](PINS.json).
The reviewed LICENSE contains GNU GPL version 3; preserve the existing
license and attribution. No PHP source is copied into a new implementation.

- ItemRepresentation specializes the common resource representation.
- AbstractResourceEntityRepresentation supplies title/display-title and
  display-description methods; template-selected properties and language/default
  handling are distinct from the underlying title access.
- Resource and value representations expose public-status methods. Their
  existence does not itself prove authorization of a response, publication
  permission, or rights for reusing a value.
- An ordinary synthetic catalogue label contract should keep title,
  description, language, provenance and publication state distinguishable.
  A missing title/description is not evidence of a different real value;
  do not infer or publish a withheld field.

## Qualification boundary

The adjacent standard-library probe verifies exact pinned blobs and the
reviewed method anchors. It never executes PHP, starts a server, accesses
live collections, imports an upstream dependency or changes a file.
A passing probe is a source-review witness, not API behavior verification.
Runtime qualification would require an independently configured test environment
and synthetic input, with explicit public-content and privacy checks.

From the repository root:

```sh
python3 scratch/public-catalogue-review/probe.py --root .
```

Keep the default branch unchanged until a separately reviewed contribution
is warranted.
