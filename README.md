# `rules_pycross` External OSS Testbed

Stress-test harness for [jvolkman/rules_pycross](https://github.com/jvolkman/rules_pycross) against **22** large, real-world open-source Python repositories across all four supported lockfile formats (`uv.lock`, `poetry.lock`, `pdm.lock`, and PEP 751 `pylock.toml`) and every major `uv` conflict topology.

> [!NOTE]
> This is an internal stress-test harness for `rules_pycross` development — not maintained Bazel builds for the upstream repositories. No third-party source code or lockfiles are vendored here; `./setup.sh` shallow-fetches pinned upstream commits into gitignored `checkouts/` and overlays the small harness files from `harnesses/`.

## Quick Start

Requires `git`, `python3`, and `bazel` / `bazelisk` (Bazel `9.3.3` via `.bazelversion`).

```bash
# 1. Fetch pinned upstream checkouts and apply Bazel harness overlays
./setup.sh

# 2. Run all 22 testbeds
./run_all.sh

# Run specific repo(s)
./run_all.sh docling-serve verl datamodel-code-generator

# Test a local rules_pycross checkout or worktree without editing MODULE.bazel
./run_all.sh --pycross ../rules_pycross

# Bypass Bazel's test cache
./run_all.sh --nocache airflow

# Run exact uv vs rules_pycross dependency-graph parity across Linux/macOS/Windows x Python versions
./run_parity.sh --pycross ../rules_pycross
```

To run a single testbed directly:

```bash
./setup.sh airflow
cd checkouts/airflow
bazel test --config=venvs //...
```

---

## `uv` Dependency-Graph Parity Matrix (15 / 15 Passing, 408 Cells)

In addition to host runtime tests (`./run_all.sh`), `./run_parity.sh` verifies **exact** dependency-graph parity (`name==version` sets and directed dependency edges, modulo Bazel's intra-cycle edge breaking) between `uv` and `rules_pycross` across all **15** `uv.lock` repositories, **3 target platforms** (`linux_x86_64`, `osx_aarch64`, `windows_x86_64`), and **2 Python versions** per repo (`3.11`/`3.12`/`3.13`/`3.14`), including variant-flag switches.

The analysis-only parity harness (`parity/`, `tools/parity.py`, `tools/uvlock.py`, `tools/envs.py`, `parity_manifest.json`) is adapted from [aignas/rules_python_testbed](https://github.com/aignas/rules_python_testbed) (Apache 2.0). For every `(scenario, platform, python)` cell:

1. `tools/uvlock.py` cross-checks `uv export --frozen` against a direct `uv.lock` walk (mismatch flags a `harness-error` rather than a false diff).
2. `parity/parity.bzl` runs an analysis-only aspect reading `PycrossPackageInfo` / `PycrossUnsupportedWheelInfo` under `--config=fail_exec` — zero wheels are installed and zero sdists are built, so the entire 15-repo / 408-cell matrix finishes in ~4 minutes.

Requires `uv` (`>= 0.10`, or `uvx` on `PATH` so `tools/uvlock.py` can auto-resolve a current `uv`) and the Python `packaging` package.

```bash
# Run all 15 uv parity repos against a local rules_pycross checkout
./run_parity.sh --pycross ../rules_pycross

# Filter by repo, scenario, platform, or Python version
./run_parity.sh --pycross ../rules_pycross --platform windows_x86_64 --python 3.14 nemo-speech
./run_parity.sh --no-bazel   # validate uv export vs lockfile walker only
```

### Upstream Platform Exclusions in `parity_manifest.json`

A few upstream lockfiles lock platform-specific wheels that have no distribution for certain OS/Python cells:

- **`marin`**: `core-cpu` and `all` are omitted because `resiliparse==0.17.2` locks plain `http://` URLs without checksums (rejected by Bazel's `rctx.download`) and only ships `cp312` wheels. `iris-default`, `iris-test`, and all `vendor/skyrl` scenarios (`linux_x86_64` / `osx_aarch64`, `py3.12`, matching `vendor/skyrl/uv.lock`) are covered.
- **`posthog`**: `windows_x86_64` is run on `hogli` only (`chdb-core==26.9.0` and `hoglint==0.2.4` do not publish Windows wheels).
- **`art`**: `variants-distributed` and `variants-distributed-cu130` omit `windows_x86_64` (`torchmonarch==0.6.0` ships Linux/macOS wheels only).
- **`warp`**: `variants-cu12` and `variants-cu13-tests` omit `osx_aarch64` (`torch+cu126` / `torch+cu130` ship Linux/Windows wheels only).
- **`nemo-speech`**: `variants-cu12` skips `(windows_x86_64, 3.14)` (`cuda-python==12.6.2.post1` ships `cp312` wheels only on Windows); `variants-cu12` on `(windows_x86_64, 3.12)` and `variants-cu13` on all 6 `(platform, python)` cells are covered.

---

## Catalog of Testbed Repositories (22 / 22 Passing)

Baseline verified against `rules_pycross` `v2.3.0` (BCR, 2026-11-30). Exact pinned commits and variant-switch test invocations live in [`manifest.json`](manifest.json). Every variant-switch test below resolves a distinct Bazel dependency graph per flag combination and asserts the switched package version or presence at runtime.

| Repo | Upstream & Commit | Lockfile Format & Scale | Py | Key Features Exercised | Baseline (`v2.3.0`) |
|---|---|---|---:|---|---|
| [`docling-serve`](harnesses/docling-serve/) | [docling-project/docling-serve](https://github.com/docling-project/docling-serve) @ `0917fbe2f0` | `uv.lock` (**5.76 MB**, 452 pkgs, 69 forked pkgs, PyPI + 6 PyTorch indexes) | **3.14** | **7-way `group` conflict** across PyPI + 6 custom indexes; 246-dist `torch+cpu` venv + live 3-way `torch` switch (`2.15.0+cpu` under `group_cpu` / `2.15.0+cu132` under `group_pypi` / `2.11.0+cu128` under `group_cu128`) | **PASS** (1 + 3 switches) |
| [`verl`](harnesses/verl/) | [verl-project/verl](https://github.com/verl-project/verl) @ `22a8903ae6` | `uv.lock` (**3.24 MB**, 392 pkgs, 30 forked pkgs incl. same-version multi-source forks, 4 indexes) | 3.12 | **6 overlapping 2-way + 3-way `extra` conflicts**, git sdist `megatron-core`, `antlr4`/`pylatexenc` sdists, live 3-way `torch` + `fastapi` switch (`2.13.0+cpu` / `2.13.0+cu130` / `2.14.0+cu130`) | **PASS** (2 + 3 switches) |
| [`airflow`](harnesses/airflow/) | [apache/airflow](https://github.com/apache/airflow) @ `bf472627` | `uv.lock` (3.17 MB, 1,009 pkgs, 143 members, 7,487 wheels, 847 sdists, 7 `uv.repo()`s) + `dev/breeze/uv.lock` | **3.14** | Giant workspace, 13 `google.*` namespaces + `googleapiclient`/`grpc`/`proto`, live `openai` switch (`3.46.0` ↔ `2.54.0` across `extra_openai` / `extra_llamaindex`), **15/18 sdist-only pkgs built** (3 need system `krb5`/`openldap` headers), 40 upstream `pytest` tests | **PASS** (10 + 2 switches) |
| [`marin`](harnesses/marin/) | [marin-community/marin](https://github.com/marin-community/marin) @ `b5c189d` | `uv.lock` (3.01 MB, 616 pkgs, 23 members, **26 overlapping conflict sets**, 6 registries) + `vendor/skyrl/uv.lock` (0.65 MB, 492 pkgs) | 3.12 | Heavy overlapping `package`+`extra` conflicts, multi-source forks, custom indexes, `torch` CPU math, **8/8 Marin PyPI sdists built** (incl. C-ext `pycosat` & `.zip` `word2number`) + 5 SkyRL sdists, live SkyRL `torch` switch (`2.11.0+cpu` ↔ `2.14.1+cu132`), 206 upstream `pytest` tests | **PASS** (6 + 2 switches) |
| [`nemo-speech`](harnesses/nemo-speech/) | [NVIDIA-NeMo/Speech](https://github.com/NVIDIA-NeMo/Speech) @ `085f576a78` | `uv.lock` (**2.41 MB**, 420 pkgs, 35 forked pkgs incl. **5-way `torch` fork**, 4 indexes) | **3.14** | **5 overlapping 2-way + 3-way `extra` conflicts** (all conflicting with `vllm`); `default`, `asr-only`, and live 3-way `torch` + `setuptools` switch (`2.14.0` / `2.11.0+cu129` / `2.12.0+cu132`, `setuptools 80.10.2` ↔ `81.0.0`) | **PASS** (2 + 3 switches) |
| [`litellm`](harnesses/litellm/) | [BerriAI/litellm](https://github.com/BerriAI/litellm) @ `f77bd937` | `uv.lock` (2.15 MB, 479 pkgs, 4 members, 6,006 wheels, 15+ extras, 7 dep groups) | **3.14** | 4-member workspace (`litellm`, `litellm-enterprise`, `litellm-proxy`, `litellm-proxy-extras`), underscore extra (`optional:extra_proxy` → `redisvl`), C++ sdist `ml_dtypes` built & imported on Py 3.14, root-editable cycle (`semantic-router → litellm`, `<3.14` marker-gated) parsed cleanly | **PASS** (3/3) |
| [`xberg`](harnesses/xberg/) | [xberg-io/xberg](https://github.com/xberg-io/xberg) @ `0b30624b8d` | `uv.lock` (1.94 MB, 327 pkgs, 2 workspace members, 9 forked pkgs) | **3.14** | **7-way `package` + `group` conflict** on workspace member `xberg-dev`; `group:dev` + `markitdown`/`pymupdf4llm` bench venvs + live `numpy` switch (`2.3.5` ↔ `2.5.5`) across `group_bench-paddleocr-python` / `group_bench-rapidocr` | **PASS** (3 + 2 switches) |
| [`crewAI`](harnesses/crewAI/) | [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) @ `77237ae` | `uv.lock` (1.84 MB, 531 pkgs, 6 members, 4,894 wheels, 3 `uv.repo()`s) | 3.13 | 6-member workspace, **8/8 sdist-only pkgs built** (`openai-whisper`, `ibm-cos-sdk*`, `antlr4-python3-runtime`, `langdetect`, `pylatexenc`, `pysher`), 116- & 125-dist `all_requirements` venvs | **PASS** (3/3) |
| [`pydantic-ai`](harnesses/pydantic-ai/) | [pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai) @ `682bb8e` | `uv.lock` (1.78 MB, 455 pkgs, 9 members, 4,918 wheels, 4 `uv.repo()`s) | **3.14** | 9-member workspace, **2/2 sdists built** (`git+https://` `strict-no-cover` + `forbiddenfruit`), 174-dist root venv, 63 upstream `pydantic_graph` `pytest` tests | **PASS** (5/5) |
| [`art`](harnesses/art/) | [OpenPipe/ART](https://github.com/OpenPipe/ART) @ `b75b8860d1` | `uv.lock` (1.66 MB, 393 pkgs, **15 overlapping pairwise `extra` conflicts**, 2 CUDA indexes) | 3.12 | Dense pairwise conflict graph across 7 extras; live exact 3-way `torch` (`2.11.0` / `2.11.0+cu128` / `2.11.0+cu130`) + 2-way `transformers` (`5.2.0` ↔ `5.12.1`) switches | **PASS** (2 + 3 switches) |
| [`lerobot`](harnesses/lerobot/) | [huggingface/lerobot](https://github.com/huggingface/lerobot) @ `712d75a` | `uv.lock` (1.27 MB, 342 pkgs, **87 extras**, 3,499 wheels) | 3.13 | 87 optional extras parsed, 4 extras built in `lerobot_ml` (93 dists) incl. third-party plugin depending on root editable (`lerobot-lancedb → lerobot`), `torch` (`2.15.0+cu132`) tensor math | **PASS** (2/2) |
| [`posthog`](harnesses/posthog/) | [PostHog/posthog](https://github.com/PostHog/posthog) @ `559d42480` | `uv.lock` (1.07 MB, 627 pkgs, 4 members, 2,486 wheels, 589 sdists, 6 `uv.repo()`s) | **3.14** | Python 3.14 end-to-end, 457-dist core venv, **4/5 sdists built** (incl. `git+https://` `infi.clickhouse_orm`; 5th `pytest-split` lacks `poetry-core` in lockfile), live `torch` (`+cu128` ↔ `+cpu`) + `onnx` (`absent` ↔ `present`) switch across `group_sentiment` / `group_inbox-ranking` | **PASS** (6 + 2 switches) |
| [`datamodel-code-generator`](harnesses/datamodel-code-generator/) | [koxudaxi/datamodel-code-generator](https://github.com/koxudaxi/datamodel-code-generator) @ `a1f10b77e1` | `uv.lock` (685 KB, 161 pkgs) | **3.14** | **Overlapping 4-way + 5-way `group` version matrix** sharing `dev` (plus stale `isort5`/`isort8` conflict entries); live `black` (`22`/`24`/`26`) × `isort` (`6`/`7`/`8`) switches | **PASS** (6 + 3 switches) |
| [`warp`](harnesses/warp/) | [NVIDIA/warp](https://github.com/NVIDIA/warp) @ `485eeefc30` | `uv.lock` (656 KB, 134 pkgs, 15 forked pkgs, 2 CUDA indexes) | **3.14** | **3 overlapping mixed `extra` + `group` conflicts**; multi-flag `extra_torch-cu13,group_tests-cu13` composition verifying both `torch` (`+cu126` ↔ `+cu130`) and `tests-cu13`-only `rmm-cu13` (`absent` ↔ `present`) | **PASS** (2 + 2 switches) |
| [`django-polymorphic`](harnesses/django-polymorphic/) | [django-commons/django-polymorphic](https://github.com/django-commons/django-polymorphic) @ `81b819cf3e` | `uv.lock` (495 KB, 131 pkgs) | **3.14** | **3 independent orthogonal 2-way `group` conflict axes** (`dj52/dj61` × `mysqlclient14/2x` × `psycopg2/3`); live multi-axis switches across `django` (`5.2.17` ↔ `6.1.1`) and `psycopg3` (`present` ↔ `absent`) | **PASS** (2 + 3 switches) |
| [`autogpt`](harnesses/autogpt/) | [Significant-Gravitas/AutoGPT](https://github.com/Significant-Gravitas/AutoGPT) @ `0a0e011` | `poetry.lock` 2.1 (`autogpt_platform/backend/`, **753 KB**, 290 pkgs, 2 groups, external sibling dir pkg `../autogpt_libs` parsed) | 3.13 | Largest Poetry 2.1 lockfile; 261-dist main & 277-dist dev `all_requirements` venvs, **4/4 sdists built** (`googlemaps`, `html2text`, `http-ece`, and GitHub commit-SHA URL tarball `moviepy`) | **PASS** (2/2) |
| [`nautobot`](harnesses/nautobot/) | [nautobot/nautobot](https://github.com/nautobot/nautobot) @ `115cb27` | `poetry.lock` 2.1 (638 KB, 255 pkgs, 5 groups, 2 local directory pkgs) | **3.14** | Poetry 2.1, Django/DRF/Celery, 127-dist main & 163-dist dev `all_requirements` venvs verifying group isolation (filtering out only the 3 pins whose transitive sdists `promise`/`pyeapi`/`python-ldap` lack locked `setuptools`) | **PASS** (2/2) |
| [`poetry`](harnesses/poetry/) | [python-poetry/poetry](https://github.com/python-poetry/poetry) @ `3cc663a` | `poetry.lock` 2.1 / Poetry 2.5.1 (229 KB, 77 pkgs, 5 groups) | **3.14** | Poetry 2.5.1, `pytest-cov` requesting `coverage[toml]` where empty `[extras]` is omitted on Py >= 3.11, 158 upstream Poetry `pytest` tests | **PASS** (2/2) |
| [`fish-diffusion`](harnesses/fish-diffusion/) | [fishaudio/fish-diffusion](https://github.com/fishaudio/fish-diffusion) @ `8e8f8cd` | `pdm.lock` **4.3** (**268 KB**, 251 pkgs, 3 groups, `cross_platform` + `static_urls = false`) | 3.10 | Legacy PDM 4.3 schema, 206-dist default & 248-dist dev+docs venvs, **16 sdists built** (incl. C++ `pyworld`, `deepspeed`, and `fonttools` via `build_mode = "always"`), `install_exclude_globs` resolving legacy `pysoundfile`/`soundfile` collision | **PASS** (2/2) |
| [`argilla`](harnesses/argilla/) | [argilla-io/argilla](https://github.com/argilla-io/argilla) @ `5338519` | `pdm.lock` **4.5.0** (`argilla/`, 230 KB, 153 pkgs, 2 groups, `inherit_metadata`) | 3.12 | Subdirectory PDM 4.5.0 lockfile, isolated `mkdocstrings[python]` split-extra test, 44-dist default & 143-dist dev `all_requirements` venvs (excludes `standardwebhooks` sdist lacking locked `setuptools`) | **PASS** (3/3) |
| [`pdm`](harnesses/pdm/) | [pdm-project/pdm](https://github.com/pdm-project/pdm) @ `61753d6` | `pdm.lock` 4.5.1 (145 KB, 101 pkgs, 8 groups) | **3.14** | Standalone PDM 4.5.1 auto-discovery (no explicit `projects`), 8 groups, 120 upstream PDM model `pytest` tests | **PASS** (3/3) |
| [`pipenv`](harnesses/pipenv/) | [pypa/pipenv](https://github.com/pypa/pipenv) @ `4a5a2ce` | `pylock.toml` PEP 751 1.0 (288 KB, 85 pkgs, `dependency-groups = ["dev"]`, 1 win32-only sdist `atomicwrites`) | 3.12 | Graphless PEP 751 `pylock.toml` exact 8-dist default-group isolation + lock-declared `group:dev` (83 dists) on both sibling `pyproject.toml` and standalone `pylock.toml` | **PASS** (4/4) |

---

## Remaining Coverage Gaps (For Future Expansion)

| Format / Feature Gap | What's Missing Today |
|---|---|
| `pdm.lock` `4.6.0` | Real-world PDM `4.6.0` lockfile with per-dependency `extra == ...` markers (`pdm#2638`) |
| PEP 751 `pylock.toml` | A second `pylock.toml` repo with Linux sdists, multiple `dependency-groups`, or `extras` (currently only `pipenv` is in the suite) |
