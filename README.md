# `rules_pycross` External OSS Testbed

Stress-test harness for [jvolkman/rules_pycross](https://github.com/jvolkman/rules_pycross) against large, real-world open-source Python repositories across all four supported lockfile formats (`uv.lock`, `poetry.lock`, `pdm.lock`, and PEP 751 `pylock.toml`).

> [!NOTE]
> This is an internal stress-test harness for `rules_pycross` development — not maintained Bazel builds for the upstream repositories. No third-party source code or lockfiles are vendored here; `./setup.sh` shallow-fetches pinned upstream commits into gitignored `checkouts/` and overlays the small harness files from `harnesses/`.

## Quick Start

Requires `git`, `python3`, and `bazel` / `bazelisk` (Bazel `9.3.3` via `.bazelversion`).

```bash
# 1. Fetch pinned upstream checkouts and apply Bazel harness overlays
./setup.sh

# 2. Run all currently passing testbeds (8 repos)
./run_all.sh

# Run all 11 repos (including currently blocked ones: lerobot, litellm, poetry)
./run_all.sh --all

# Run specific repo(s)
./run_all.sh airflow posthog pdm

# Test a local rules_pycross checkout or worktree without editing MODULE.bazel
./run_all.sh --all --pycross ../rules_pycross

# Bypass Bazel's test cache
./run_all.sh --nocache airflow
```

To run a single testbed directly:

```bash
./setup.sh airflow
cd checkouts/airflow
bazel test --config=venvs //...
```

---

## Catalog of Testbed Repositories

Baseline recorded against `rules_pycross` `main` @ `88807e5` (2026-11-29). Exact pinned commits live in [`manifest.json`](manifest.json).

| Repo | Upstream & Commit | Lockfile Format & Scale | Py | Key Features Exercised | Baseline (`88807e5`) |
|---|---|---|---:|---|---|
| [`airflow`](harnesses/airflow/) | [apache/airflow](https://github.com/apache/airflow) @ `bf472627` | `uv.lock` (3.17 MB, 1,009 pkgs, 143 members, 7,487 wheels, 847 sdists, 8 `uv.repo()`s) + `dev/breeze/uv.lock` | 3.12 | Giant workspace, multi-version forks, 16 `google.*` hybrid namespaces, conflict variants (`openai`/`llamaindex`), 18 sdist-only pkgs (15/18 build; 3 need system `krb5`/`openldap` headers), 40 upstream `pytest` tests | **PASS** (10/10) |
| [`marin`](harnesses/marin/) | [marin-community/marin](https://github.com/marin-community/marin) @ `b5c189d` | `uv.lock` (3.01 MB, 616 pkgs, 23 members, 26 overlapping conflict sets, 6 registries, 11 `uv.repo()`s) + `vendor/skyrl/uv.lock` (0.65 MB, 492 pkgs) | 3.12 | Heavy overlapping conflicts, multi-source forks, custom indexes, `torch` CPU math, C-ext sdist (`pycosat`), `.zip` sdist (`word2number`), 8/8 PyPI sdists + 6 SkyRL sdists, 206 upstream `pytest` tests | **PASS** (5/5) |
| [`posthog`](harnesses/posthog/) | [PostHog/posthog](https://github.com/PostHog/posthog) @ `559d42480` | `uv.lock` (1.07 MB, 627 pkgs, 4 members, 2,486 wheels, 589 sdists, 6 `uv.repo()`s) | **3.14** | Python 3.14 end-to-end, dep-group conflict (`[sentiment, inbox-ranking]`), 2 `git+https://` deps (`?rev=` + `?tag=`), PyTorch CPU index, 194-pin `all_requirements`, 4/5 sdists built | **PASS** (6/6 + variant switches) |
| [`pydantic-ai`](harnesses/pydantic-ai/) | [pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai) @ `682bb8e` | `uv.lock` (1.78 MB, 455 pkgs, 9 members, 4,918 wheels, 4 `uv.repo()`s) | 3.12 | 9-member workspace, `git+https://` sdist (`strict-no-cover`), `forbiddenfruit` sdist (2/2 built), 63 upstream `pydantic_graph` `pytest` tests | **PASS** (4/4) |
| [`crewAI`](harnesses/crewAI/) | [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) @ `77237ae` | `uv.lock` (1.84 MB, 531 pkgs, 6 members, 4,894 wheels, 4 `uv.repo()`s) | 3.12 | 6-member workspace, 8/8 sdist-only pkgs built (`openai-whisper`, `ibm-cos-sdk*`, `antlr4-python3-runtime`, `langdetect`, `pylatexenc`, `pysher`), 117 & 126 dist `all_requirements` venvs | **PASS** (2/2) |
| [`lerobot`](harnesses/lerobot/) | [huggingface/lerobot](https://github.com/huggingface/lerobot) @ `712d75a` | `uv.lock` (1.27 MB, 342 pkgs, **87 extras**, 3,499 wheels, PyTorch CPU index) | 3.12 | 87 optional extras, third-party plugin depending on root editable (`lerobot-lancedb → lerobot`) | **BLOCKED** (Bug #1) |
| [`litellm`](harnesses/litellm/) | [BerriAI/litellm](https://github.com/BerriAI/litellm) @ `f77bd937` | `uv.lock` (2.15 MB, 479 pkgs, 4 members, 6,006 wheels, 15+ extras, 7 dep groups) | 3.12 | Large workspace, underscore extra (`extra_proxy` vs `extra-proxy`), third-party plugin depending on root editable (`semantic-router → litellm`) | **BLOCKED** (Bugs #5 & #1) |
| [`nautobot`](harnesses/nautobot/) | [nautobot/nautobot](https://github.com/nautobot/nautobot) @ `115cb27` | `poetry.lock` 2.1 (638 KB, 255 pkgs, 5 groups, 2 local directory pkgs) | 3.12 | Poetry 2.1, Django/DRF/Celery, local dir pkgs (`example-app*`), 3 `setuptools` sdists without `setuptools` locked | **PASS** (2/2; 0/3 sdists) |
| [`poetry`](harnesses/poetry/) | [python-poetry/poetry](https://github.com/python-poetry/poetry) @ `3cc663a` | `poetry.lock` 2.1 / Poetry 2.5.1 (229 KB, 77 pkgs, 5 groups) | 3.12 | Poetry 2.5.1, `pytest-cov` requesting `coverage[toml]` where empty `[extras]` is omitted on Py >= 3.11 | **BLOCKED** (Bug #4) |
| [`pdm`](harnesses/pdm/) | [pdm-project/pdm](https://github.com/pdm-project/pdm) @ `61753d6` | `pdm.lock` 4.5.1 (145 KB, 101 pkgs, 8 groups) | 3.12 | Standalone PDM 4.5.1, 8 groups, 246+ upstream PDM model `pytest` tests | **PASS** (3/3; workaround for Bug #2) |
| [`pipenv`](harnesses/pipenv/) | [pypa/pipenv](https://github.com/pypa/pipenv) @ `4a5a2ce` | `pylock.toml` PEP 751 1.0 (288 KB, 85 pkgs, `dependency-groups = ["dev"]`, 1 sdist `atomicwrites`) | 3.12 | Real PEP 751 `pylock.toml` with sibling `pyproject.toml` vs. standalone copy (`standalone_pylock/pylock.toml`) | **PASS** (2/2; workaround for Bug #3) |

---

## Known Issues & Harness Workarounds to Remove After Fixes Land

1. **Bug #1 (`lerobot`, `litellm`)** — Third-party package depending on an editable workspace member (`lerobot-lancedb → lerobot`, `semantic-router → litellm`) fails with `Missing package <member>@<ver>`.
2. **Bug #2 (`harnesses/pdm/MODULE.bazel`)** — Currently sets `projects = ["pdm"]` on `pdm.repo()`. Remove `projects = ["pdm"]` to verify standalone `pdm.lock` auto-discovery.
3. **Bug #3 (`harnesses/pipenv/MODULE.bazel`)** — Currently uses a separate `//standalone_pylock:pylock.toml` workspace for `dev`. Request `dependency_groups = ["default", "group:dev"]` directly against `//:pylock.toml` once fixed.
4. **Bug #4 (`poetry`)** — `pytest-cov` requests `coverage[toml]` where Poetry omits empty `[extras]` on Python >= 3.11.
5. **Bug #5 (`harnesses/litellm/MODULE.bazel`)** — Currently uses `optional:extra-proxy`. Change back to `optional:extra_proxy` (as declared in `pyproject.toml`) to verify PEP 685 normalization.
6. **Finding #6 (`nautobot`)** — `setuptools_build` skips the `required_build_packages` pre-check when `setuptools` is absent from a lockfile.

---

## Large Untested OSS Candidates

Identified for potential future expansion (lockfile sizes as of 2026-11-29):

| Upstream Repo | Lockfile Path & Format | Size | Why It's Interesting |
|---|---|---:|---|
| [NVIDIA-NeMo/Speech](https://github.com/NVIDIA-NeMo/Speech) | `uv.lock` | 2.36 MB | Large ML/audio dependency graph |
| [dlt-hub/dlt](https://github.com/dlt-hub/dlt) | `uv.lock` | 1.77 MB | Conflicts + git dependencies + many connectors |
| [mlflow/mlflow](https://github.com/mlflow/mlflow) | `uv.lock` | 1.63 MB | Broad ML ecosystem integrations |
| [zulip/zulip](https://github.com/zulip/zulip) | `uv.lock` | 1.33 MB | Large Django web application |
| [Unstructured-IO/unstructured](https://github.com/Unstructured-IO/unstructured) | `uv.lock` | 1.29 MB | Heavy document/OCR/ML optional extras |
| [PrefectHQ/prefect](https://github.com/PrefectHQ/prefect) | `uv.lock` | 1.26 MB | Multi-package workflow orchestration |
| [Significant-Gravitas/AutoGPT](https://github.com/Significant-Gravitas/AutoGPT) | `autogpt_platform/backend/poetry.lock` | 753 KB | Largest Poetry 2.5.1 lockfile found |
| [fishaudio/fish-diffusion](https://github.com/fishaudio/fish-diffusion) | `pdm.lock` | 268 KB | Largest `pdm.lock` found (251 pkgs) |
| [argilla-io/argilla](https://github.com/argilla-io/argilla) | `argilla/pdm.lock` | 230 KB | Large `pdm.lock` (153 pkgs) |
