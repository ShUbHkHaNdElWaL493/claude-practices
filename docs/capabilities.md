# What is installed

## Global (`~/.claude`)
| Item | What it does |
|---|---|
| `model: opusplan` | Opus in plan mode, Sonnet while editing |
| `explorer` agent (Haiku) | broad codebase searches; returns `file:line` answers |
| `test-runner` agent (Haiku) | runs /check; returns only the summary and the failures |
| `test-writer` agent (Sonnet) | writes a few focused tests |
| `reviewer` agent (Sonnet) | reviews your diff before you commit |
| `/setup`, `/check`, `/add-workflow`, `/commit` | the project workflow |
| permissions | read-only commands run freely; git writes, package installs and docker rm/prune/compose ask; secrets, `sudo` and `rm -rf /` or `~` are denied |
| status line, notification | model · context % · cost · branch; a desktop notification when Claude waits |
| `practices-check`, `practices-setup` | the same scripts, from any terminal (`~/.local/bin`) |

## Stacks (`/setup <stack>...`)
| Stack | Mandatory tests | Checks (`/check` = CI) | Edit hook |
|---|---|---|---|
| `python` | every module imports | uv sync, ruff lint/format, pytest | ruff format |
| `js-ts` | every `src/` module loads | eslint (incl. naming), tsc, vitest, build | prettier |
| `cpp` | a GoogleTest target in ctest | clang-format, cmake build, ctest, clang-tidy (incl. naming) | clang-format |
| `ros` | per package: ament lint, unit tests if it has code, one launch test if it has nodes | colcon build/test, clang-format, clang-tidy, XML/YAML/URDF | clang-format, XML/YAML validation |
| `docker` | builds, runs as non-root, smoke command | hadolint, container smoke test | hadolint |

Empty projects also get a small example (code plus 2–3 tests) per stack. In existing projects nothing is
overwritten: the /setup report lists config to complete, missing mandatory tests and missing tools.

## Naming convention
`my_variable` · `myFunction` · `MyClass` · `UPPER_SNAKE`. eslint enforces it for JS/TS and clang-tidy for
C++. In Python, Claude follows it by convention. ROS names (packages, nodes, topics, params, frames) are snake_case.

## Layers
`~/.claude/CLAUDE.md` (global rules) → `<project>/CLAUDE.md` (one section per stack) →
`<project>/.claude/settings.json` (stack permissions and hooks) → `CLAUDE.local.md` (your notes, gitignored).
