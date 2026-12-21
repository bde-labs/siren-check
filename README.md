Check one saved French SIREN or SIRET with the INSEE left-to-right parity rule.

[![Checks](https://github.com/bde-labs/siren-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/siren-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-blue)

## Quickstart

Run directly with uvx:

```sh
uvx --from git+https://github.com/bde-labs/siren-check siren-check samples/clean-siren.txt
```

Or install with pipx:

```sh
pipx install git+https://github.com/bde-labs/siren-check
siren-check samples/clean-siren.txt
```

From a checkout, run:

```sh
python3 -B -m siren_check samples/clean-siren.txt
```

## Example

```text
$ siren-check samples/clean-siren.txt
siren-check 422260208
```

```text
$ siren-check samples/bad-check.txt
error bad-check
```

```text
$ siren-check samples/clean-siret.txt
siren-check 42226020800026
```

## What it checks

The file holds one identifier. Nine ASCII digits are a SIREN. Fourteen ASCII digits are a SIRET. Odd ranks, counted from the left starting at 1, are doubled. The decimal digits of each product are added to the even-rank digits. The total must be a multiple of 10, and 0 is a multiple of 10.

One trailing line feed is ignored. A space, a dot, a hyphen, or a letter is rejected.

## Scope and non-goals

The tool reads one saved file. It does not contact a business register. It does not accept a 5-digit establishment suffix by itself. It does not remove spaces or punctuation. It does not decide which legal unit a number belongs to.

## Contributing

Issues, extra fixtures, and pull requests are welcome. Please include a short input file and the one-line result you expect.
