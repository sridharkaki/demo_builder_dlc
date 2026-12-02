# rolldice

A tiny, dependency-free dice-rolling CLI.

## Problem & scope

Tabletop RPG players, game masters, and testers need quick, correct random
dice rolls from standard notation without internet access or heavyweight
tools. `rolldice` solves exactly that and nothing more.

- **Who uses it:** tabletop gamers and anyone scripting simple randomness.
- **Minimum useful functionality:** parse `NdS[+/-K]`, roll uniformly, print
  each die plus total, accept multiple expressions, report invalid input.
- **Fits in 300 LOC:** single small module + tests + this README; stdlib only.

### Notation

`NdS[+/-K]` — `N` dice of `S` sides plus modifier `K`.
`N` defaults to `1`, `K` defaults to `0`, `d`/`D` both accepted.

- `d20` → one d20 · `2d6+3` → two d6 + 3 · `4dF` is **not** supported.

## Requirements

**Functional:** parse `NdS[+/-K]`; `1<=N<=10000`, `S>=1`; uniform `1..S` per die;
sum + modifier; multiple expressions per call; `-h/--help`; clear errors.
**Non-functional:** no third-party dependencies; stdlib `random`; Python 3.9+;
non-zero exit on invalid input; deterministic with an injected `random.Random`.
**Inputs/outputs:** argv notation(s) → stdout `notation: d1+d2...±K = total`.
**Failure scenarios:** malformed notation, count/sides `< 1`, empty argv,
unknown flag → message on stderr + non-zero exit (`2` no args, `1` invalid).

### Acceptance criteria

- `python rolldice.py d20` prints one total in `[1,20]`.
- `python rolldice.py 2d6+3` prints breakdown and total in `[5,15]`.
- Invalid notation exits non-zero with a clear message; valid args still run.
- `python -m unittest` passes; no secrets; total LOC <= 300.

## Architecture

- `rolldice.py` — single module; **no framework, no third-party packages**.
  - `parse(notation) -> (count, sides, modifier)`; `NotationError`.
  - `roll(notation, rng=None) -> Roll`; `Roll.total`; injectable `rng`.
  - `main(argv=None) -> int`; CLI loop; reads only `argv`, no files/network.
- `test_rolldice.py` — stdlib `unittest`; seeded RNG; boundary/invalid tests.
- `.gitignore` — excludes `__pycache__/`.

**Data flow:** `argv -> parse -> roll (rng.randint) -> format -> stdout`;
errors -> `stderr` + exit code. **Decisions:** one module over packages;
pure functions over classes; `dataclass` result; no dependency manager.

## Usage

```sh
python rolldice.py d20
python rolldice.py 2d6+3 1d4        # multiple expressions
python rolldice.py --help
```

## Testing

```sh
python -m unittest -v
python -m py_compile rolldice.py test_rolldice.py
```

Covers normal output, seeded determinism, bounds (`1d1`, count `1`, sides
`1`), invalid notation, empty input, help, exit codes, and error recovery.
