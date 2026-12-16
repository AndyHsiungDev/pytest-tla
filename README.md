# pytest-tla

Lightweight formal verification for pytest. Check whether a test's **observed
behavior is allowed by a TLA+ model**. Start with one fixture and one marked
test. The plugin depends only on pytest and runs the TLC model checker through Java.

Suppose an approval endpoint returns success but never saves the decision.
An assertion on the response still passes. With pytest-tla, a fixture also
observes the stored decision. If the model requires a decision for every
approval, pytest reports the first observation it cannot explain.

[Documentation](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/index.md) · [Runnable examples](https://github.com/AndyHsiungDev/pytest-tla/blob/main/examples/README.md)

## Install

You need Python 3.11+, pytest 8+, Java on `PATH` and a local
[`tla2tools.jar`](https://github.com/tlaplus/tlaplus/releases/tag/v1.7.4) from TLA+ tools 1.7.4.
From the repository root in an activated virtual environment, run

```sh
export TLA2TOOLS_JAR=/absolute/path/to/tla2tools.jar
python -m pip install .
```

## Quickstart

Follow the [two-file approval example](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/quickstart.md) to write a TLA+
model and check an observed pytest trace. The guide also shows how to apply
the same model to plain Python, Django, and FastAPI.

See the [regression workflow](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/regression.md) for coverage, replay, and PR checks.

## Limitations

A passing trace means one model path explains the recorded observations.
Untested inputs, other schedules, and unobserved effects are outside that result.
See [runtime semantics and limitations](https://github.com/AndyHsiungDev/pytest-tla/blob/main/docs/runtime.md) for details.

## Contributions

Bug reports, small reproductions, documentation fixes and examples using
other storage backends are welcome. See [CONTRIBUTING.md](https://github.com/AndyHsiungDev/pytest-tla/blob/main/CONTRIBUTING.md)
for local setup, test commands and pull request guidance. Released under the
[MIT license](https://github.com/AndyHsiungDev/pytest-tla/blob/main/LICENSE).
