# `rules_pycross` External OSS Testbed

Stress-test harness for [jvolkman/rules_pycross](https://github.com/jvolkman/rules_pycross) against large, real-world open-source Python repositories across all four supported lockfile formats (`uv.lock`, `poetry.lock`, `pdm.lock`, and PEP 751 `pylock.toml`).

> [!NOTE]
> This is an internal stress-test harness for `rules_pycross` development — not maintained Bazel builds for the upstream repositories. No third-party source code or lockfiles are vendored here; `./setup.sh` shallow-fetches pinned upstream commits into gitignored `checkouts/` and overlays the small harness files from `harnesses/`.

## Quick Start

Requires `git`, `python3`, and `bazel` / `bazelisk` (Bazel `9.3.3` via `.bazelversion`).

```bash
# 1. Fetch pinned upstream checkouts and apply Bazel harness overlays
./setup.sh

# 2. Run all 11 testbeds
./run_all.sh

# Run specific repo(s)
./run_all.sh airflow posthog pdm

# Test a local rules_pycross checkout or worktree without editing MODULE.bazel
./run_all.sh --pycross ../rules_pycross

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

Baseline verified against `rules_pycross` `main` @ `0c72def` (includes PRs `#484` and `#485`, 2026-11-29). Exact pinned commits live in [`manifest.json`](manifest.json).

| Repo | Upstream & Commit | Lockfile Format & Scale | Py | Key Features Exercised | Baseline (`0c72def`) |
|---|---|---|---:|---|---|
| [`airflow`](harnesses/airflow/) | [apache/airflow](https://github.com/apache/airflow) @ `bf472627` | `uv.lock` (3.17 MB, 1,009 pkgs, 143 members, 7,487 wheels, 847 sdists, 8 `uv.repo()`s) + `dev/breeze/uv.lock` | 3.12 | Giant workspace, multi-version forks, 16 `google.*` hybrid namespaces, conflict variants (`openai`/`llamaindex`), 18 sdist-only pkgs (15/18 build; 3 need system `krb5`/`openldap` headers), 40 upstream `pytest` tests | **PASS** (10/10) |
| [`marin`](harnesses/marin/) | [marin-community/marin](https://github.com/marin-community/marin) @ `b5c189d` | `uv.lock` (3.01 MB, 616 pkgs, 23 members, 26 overlapping conflict sets, 6 registries, 11 `uv.repo()`s) + `vendor/skyrl/uv.lock` (0.65 MB, 492 pkgs) | 3.12 | Heavy overlapping conflicts, multi-source forks, custom indexes, `torch` CPU math, C-ext sdist (`pycosat`), `.zip` sdist (`word2number`), 8/8 PyPI sdists + 6 SkyRL sdists, 206 upstream `pytest` tests | **PASS** (5/5) |
| [`posthog`](harnesses/posthog/) | [PostHog/posthog](https://github.com/PostHog/posthog) @ `559d42480` | `uv.lock` (1.07 MB, 627 pkgs, 4 members, 2,486 wheels, 589 sdists, 6 `uv.repo()`s) | **3.14** | Python 3.14 end-to-end, dep-group conflict (`[sentiment, inbox-ranking]`), 2 `git+https://` deps (`?rev=` + `?tag=`), PyTorch CPU index, 194-pin `all_requirements`, 4/5 sdists built | **PASS** (6/6 + variant switches) |
| [`pydantic-ai`](harnesses/pydantic-ai/) | [pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai) @ `682bb8e` | `uv.lock` (1.78 MB, 455 pkgs, 9 members, 4,918 wheels, 4 `uv.repo()`s) | 3.12 | 9-member workspace, `git+https://` sdist (`strict-no-cover`), `forbiddenfruit` sdist (2/2 built), 63 upstream `pydantic_graph` `pytest` tests | **PASS** (4/4) |
| [`crewAI`](harnesses/crewAI/) | [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) @ `77237ae` | `uv.lock` (1.84 MB, 531 pkgs, 6 members, 4,894 wheels, 4 `uv.repo()`s) | 3.12 | 6-member workspace, 8/8 sdist-only pkgs built (`openai-whisper`, `ibm-cos-sdk*`, `antlr4-python3-runtime`, `langdetect`, `pylatexenc`, `pysher`), 117 & 126 dist `all_requirements` venvs | **PASS** (2/2) |
| [`lerobot`](harnesses/lerobot/) | [huggingface/lerobot](https://github.com/huggingface/lerobot) @ `712d75a` | `uv.lock` (1.27 MB, 342 pkgs, **87 extras**, 3,499 wheels, PyTorch CPU index) | 3.12 | 87 optional extras, third-party plugin depending on root editable (`lerobot-lancedb → lerobot`), `torch` CPU tensor math | **PASS** (1/1) |
| [`litellm`](harnesses/litellm/) | [BerriAI/litellm](https://github.com/BerriAI/litellm) @ `f77bd937` | `uv.lock` (2.15 MB, 479 pkgs, 4 members, 6,006 wheels, 15+ extras, 7 dep groups) | 3.12 | Large workspace, underscore extra (`optional:extra_proxy` PEP 685 canonicalization), third-party plugin depending on root editable (`semantic-router → litellm`) | **PASS** (2/2) |
| [`nautobot`](harnesses/nautobot/) | [nautobot/nautobot](https://github.com/nautobot/nautobot) @ `115cb27` | `poetry.lock` 2.1 (638 KB, 255 pkgs, 5 groups, 2 local directory pkgs) | 3.12 | Poetry 2.1, Django/DRF/Celery, local dir pkgs (`example-app*`), clean `PycrossSdistBuildConfigError` for `setuptools` sdists without `setuptools` locked | **PASS** (2/2) |
| [`poetry`](harnesses/poetry/) | [python-poetry/poetry](https://github.com/python-poetry/poetry) @ `3cc663a` | `poetry.lock` 2.1 / Poetry 2.5.1 (229 KB, 77 pkgs, 5 groups) | 3.12 | Poetry 2.5.1, `pytest-cov` requesting `coverage[toml]` where empty `[extras]` is omitted on Py >= 3.11, 158 upstream Poetry `pytest` tests | **PASS** (2/2) |
| [`pdm`](harnesses/pdm/) | [pdm-project/pdm](https://github.com/pdm-project/pdm) @ `61753d6` | `pdm.lock` 4.5.1 (145 KB, 101 pkgs, 8 groups) | 3.12 | Standalone PDM 4.5.1 auto-discovery (no explicit `projects`), 8 groups, 246+ upstream PDM model `pytest` tests | **PASS** (3/3) |
| [`pipenv`](harnesses/pipenv/) | [pypa/pipenv](https://github.com/pypa/pipenv) @ `4a5a2ce` | `pylock.toml` PEP 751 1.0 (288 KB, 85 pkgs, `dependency-groups = ["dev"]`, 1 sdist `atomicwrites`) | 3.12 | Graphless PEP 751 `pylock.toml` default-group isolation + lock-declared `group:dev` on both sibling `pyproject.toml` and standalone `pylock.toml` | **PASS** (4/4) |

---

## Large & Complex-Conflict Untested Candidates

Identified for potential future expansion (lockfile sizes as of 2026-11-29):

| Upstream Repo | Lockfile Path & Format | Size | Why It's Interesting |
|---|---|---:|---|
| [docling-project/docling-serve](https://github.com/docling-project/docling-serve) | `uv.lock` | 5.76 MB | 7-way `group` conflict (`pypi`/`cpu`/`cu126..130`/`rocm*`) across 7 PyTorch indexes |
| [verl-project/verl](https://github.com/verl-project/verl) | `uv.lock` | 3.24 MB | 6 overlapping 2-way + 3-way `extra` conflicts across 4 custom wheelhouses |
| [NVIDIA-NeMo/Speech](https://github.com/NVIDIA-NeMo/Speech) | `uv.lock` | 2.41 MB | 5 overlapping 2-way + 3-way `extra` conflicts across 4 indexes |
| [xberg-io/xberg](https://github.com/xberg-io/xberg) | `uv.lock` | 1.94 MB | 7-way `package` + `group` conflict on a workspace member |
| [dlt-hub/dlt](https://github.com/dlt-hub/dlt) | `uv.lock` | 1.77 MB | Conflicts + git dependencies + many connectors |
| [OpenPipe/ART](https://github.com/OpenPipe/ART) | `uv.lock` | 1.66 MB | 15 overlapping pairwise `extra` conflicts across 7 extras + 2 CUDA indexes |
| [mlflow/mlflow](https://github.com/mlflow/mlflow) | `uv.lock` | 1.63 MB | Broad ML ecosystem integrations |
| [aws/bedrock-agentcore-sdk-python](https://github.com/aws/bedrock-agentcore-sdk-python) | `uv.lock` | 1.13 MB | Overlapping mixed `extra` + `group` conflicts |
| [NVIDIA/warp](https://github.com/NVIDIA/warp) | `uv.lock` | 656 KB | 3 overlapping mixed `extra` + `group` conflicts + 2 CUDA indexes |
| [datamodel-code-generator](https://github.com/koxudaxi/datamodel-code-generator) | `uv.lock` | 685 KB | Overlapping 4-way + 5-way `group` version matrix sharing `dev` |
| [django-commons/django-polymorphic](https://github.com/django-commons/django-polymorphic) | `uv.lock` | 495 KB | 3 independent orthogonal 2-way `group` conflict axes |
| [Significant-Gravitas/AutoGPT](https://github.com/Significant-Gravitas/AutoGPT) | `autogpt_platform/backend/poetry.lock` | 753 KB | Largest Poetry 2.5.1 lockfile found |
| [fishaudio/fish-diffusion](https://github.com/fishaudio/fish-diffusion) | `pdm.lock` | 268 KB | Largest `pdm.lock` found (251 pkgs) |
| [argilla-io/argilla](https://github.com/argilla-io/argilla) | `argilla/pdm.lock` | 230 KB | Large `pdm.lock` (153 pkgs) |
