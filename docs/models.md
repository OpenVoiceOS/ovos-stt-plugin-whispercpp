# Models

<!-- agent-hint
covers: accepted model names, default model, download, engine settings, configuration presets
source: ovos_stt_plugin_whispercpp/__init__.py, test/end2end/test_e2e_listener.py
generated: no
verify: python3 docs/check_examples.py
see: docs/languages.md, docs/usage.md
-->

This page helps you select a Whisper model for the plugin.

## Model names

Set the name in the `model` key. The default is `base`.

```json
{
  "stt": {
    "module": "ovos-stt-plugin-whispercpp",
    "ovos-stt-plugin-whispercpp": {
      "model": "small"
    }
  }
}
```

| Model | Languages |
|---|---|
| `tiny.en` | English only |
| `tiny` | multilingual |
| `base.en` | English only |
| `base` | multilingual |
| `small.en` | English only |
| `small` | multilingual |
| `medium.en` | English only |
| `medium` | multilingual |
| `large` | multilingual |

The [Whisper project](https://github.com/openai/whisper) describes the English-only and the multilingual models. The plugin does not set the language from the model name. With a `.en` model, keep the language at `en`.

The plugin accepts only the names in this table. It checks the name with an `assert`, so another name, such as `large-v3` or a file path, stops the load with an `AssertionError`.

The plugin accepts `large`, but `pywhispercpp` 1.2.0 and later cannot download a model with that name. It logs `Invalid model name`, and it gets no model file. Use `medium` or a smaller model. [Issue #30](https://github.com/OpenVoiceOS/ovos-stt-plugin-whispercpp/issues/30) tracks this problem.

## Download

The plugin creates the engine when it loads. At that time, `pywhispercpp` downloads the model if the computer does not have it. This does not work for `large`. On Linux, the files are in `~/.local/share/pywhispercpp/models/`. The `tiny` model is about 74 MB. The [whisper.cpp README](https://github.com/ggerganov/whisper.cpp) gives the disk and memory use of each model.

## Fixed engine settings

The plugin starts the engine with these settings. No configuration key changes them.

| Setting | Value |
|---|---|
| `language` | `"auto"` |
| `print_realtime` | `False` |
| `print_progress` | `False` |
| `print_timestamps` | `False` |
| `single_segment` | `True` |

Each call to `execute` gives its own language to the engine, so `language="auto"` is only the start value. The plugin returns the text of the first segment.

## Configuration presets

The plugin also registers `ovos-stt-plugin-whispercpp.config` in the `opm.stt.config` entry point group. Configuration tools can read it to offer a choice of models. It holds these three presets for each of the 99 codes in the [plugin language table](languages.md):

| Model | Display name | Priority | Offline |
|---|---|---|---|
| `tiny` | WhisperCPP (Tiny) | 50 | yes |
| `base` | WhisperCPP (Base) | 55 | yes |
| `small` | WhisperCPP (Small) | 60 | yes |

---
[Home](index.md) · [Next →](languages.md)
