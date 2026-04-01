# AGENTS.md

## Purpose

This repository contains a Python utility for converting XLSForm-based survey exports into human-readable datasets.

Agents should improve, extend, and maintain this tool without changing its core behavior.

## Core Responsibilities

Agents working in this codebase should:

1. Maintain correctness of data decoding.
2. Ensure compatibility with XLSForm structure.
3. Preserve human-readable outputs intended for safe sharing.
4. Avoid introducing breaking changes to column mappings.

## Key Concepts

### XLSForm Structure

The `survey` sheet defines questions and typically includes:

- `type`
- `name`
- `label`

The `choices` sheet defines value-to-label mappings and typically includes:

- `list_name`
- `name` or `value`
- `label`

### Supported Data Types

Agents must handle:

- `select_one`
- `select_multiple`
- expanded binary fields such as `q2_2_1`

### Column Transformations

Agents must preserve:

- human-readable column names
- mapping logic
- `_label` fields
- expanded field renaming
- protection against exposing internal question identifiers in shared outputs

### Sensitive Data Rules

Always remove:

- `KEY`
- `deviceid`

Always keep:

- `instanceID`

Never expose:

- XLSForm logic externally
- internal question identifiers in shared outputs when descriptive labels are available
- raw coded data in audit outputs

## Coding Guidelines

- prefer vectorized pandas operations over `.apply()`
- avoid assumptions about data types such as strings, floats, or `NaN`
- ensure column names remain unique
- write defensive code for real-world messy data

## Testing Expectations

Agents should validate:

- correct label mapping
- correct handling of `select_multiple`
- no crashes with missing or malformed data
- consistent output structure

## Allowed Improvements

Agents are encouraged to:

- add a CLI interface
- add logging
- improve performance
- modularize code
- add unit tests

## Forbidden Changes

Agents must not:

- remove audit-safe output logic
- reintroduce internal question IDs into shared human-readable outputs
- expose sensitive fields
- hardcode survey-specific values
- assume fixed column names

## Future Directions

Potential enhancements include:

- an API wrapper
- Cloud Run deployment
- a schema validation layer
- streaming processing

## Philosophy

This tool is not just a script. It is:

- a data normalization layer
- a human-readable export layer for sharing and analysis
- a reusable component for data systems

Treat it as production-grade infrastructure, not a one-off utility.
