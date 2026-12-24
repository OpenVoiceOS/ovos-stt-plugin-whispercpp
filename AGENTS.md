# ovos-stt-plugin-whispercpp

An OpenVoiceOS STT plugin that runs Whisper models on the device through `pywhispercpp`.

## Map

| Path | Content |
|---|---|
| `ovos_stt_plugin_whispercpp/__init__.py` | The plugin: `WhispercppSTT` and the presets `WhispercppSTTConfig` |
| `ovos_stt_plugin_whispercpp/version.py` | The version. The release workflows edit it. Do not edit it by hand |
| `pyproject.toml` | Metadata, dependencies and the `opm.stt` and `opm.stt.config` entry points |
| `test/end2end/` | Two tests that run the `tiny` model on `fixtures/command.wav` |
| `scripts/` | Version bump scripts. No workflow file of this repository names them |
| `Dockerfile` | A recipe that starts `ovos-stt-server` with this engine. No workflow file builds it |
| `docs/` | The pages and `check_examples.py` |
| `.github/workflows/` | Calls to the reusable workflows of `OpenVoiceOS/gh-automations`. `conventional-label.yml` runs `bcoe/conventional-release-labels` |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test              # build_tests.yml, coverage.yml
.venv/bin/pytest test/end2end/     # ovoscope.yml
ruff check .                       # lint.yml
python3 docs/check_examples.py     # the pages against the source
```

The first test run downloads the `tiny` model. No workflow file runs `docs/check_examples.py`.

## Rules

- Pull requests go to `dev`. A merged pull request publishes an alpha (`release_workflow.yml`), unless it changes only documentation, or `allcontributors[bot]` or `pre-commit-ci[bot]` opened it.
- A push to `master` publishes a stable release (`publish_stable.yml`).

## Checks

- Use conventional commit titles. `conventional-label.yml` sets the release labels from them.
- `license_check.yml` checks the licenses of the dependencies. `pip_audit.yml` checks them for known vulnerabilities.
- `docs/check_examples.py` compares the model names, the configuration keys, the engine settings, the presets and the language table with the source. Change the pages with the code.
