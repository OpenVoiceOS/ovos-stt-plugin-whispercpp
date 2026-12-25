# ovos-stt-plugin-whispercpp

<!-- agent-hint
covers: what the plugin does, install, configuration, one Python example and the links into docs/
source: ovos_stt_plugin_whispercpp/__init__.py, pyproject.toml, test/end2end/test_e2e_listener.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) speech-to-text (STT) plugin transcribes speech with [whisper.cpp](https://github.com/ggerganov/whisper.cpp), through the [pywhispercpp](https://github.com/absadiki/pywhispercpp) Python binding. It runs OpenAI Whisper models on your device. The plugin downloads a model on first use.

## Install

```bash
uv pip install ovos-stt-plugin-whispercpp
```

Run this command in the environment that runs OpenVoiceOS. The package requires `ovos-plugin-manager>=2.1.1,<3.0.0`. `pywhispercpp` describes its prebuilt PyPI wheels as CPU builds.

## Configuration

Add this to `mycroft.conf`, then restart OpenVoiceOS:

```json
{
  "stt": {
    "module": "ovos-stt-plugin-whispercpp",
    "ovos-stt-plugin-whispercpp": {}
  }
}
```

Put these keys in the `ovos-stt-plugin-whispercpp` section:

| Key | Default | Effect |
|---|---|---|
| `model` | `base` | The Whisper model to load. [Models](docs/models.md) lists the accepted names. |
| `lang` | `stt.lang`, else the global `lang` | The language that the plugin uses when the caller gives none. |

## Example

This example transcribes the test recording of this repository. Run it from the root of a clone.

```python
from ovos_plugin_manager.utils.audio import AudioFile
from ovos_stt_plugin_whispercpp import WhispercppSTT

stt = WhispercppSTT(config={"model": "tiny"})

with AudioFile("test/end2end/fixtures/command.wav") as source:
    audio = source.read()

print(stt.execute(audio, language="en"))
```

The recording says "what time is it in london". The end-to-end test requires that the transcript of the `tiny` model contains `time` or `london`.

## Known problem

[Issue #4](https://github.com/OpenVoiceOS/ovos-stt-plugin-whispercpp/issues/4) reports that the plugin sometimes returns the same transcript for every input.

## Documentation

| Page | What you get there |
|---|---|
| [Models](docs/models.md) | The model names, the download, the fixed engine settings |
| [Languages](docs/languages.md) | How the plugin selects the language |
| [Use the plugin](docs/usage.md) | Python calls, audio format, HTTP server |
| [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/stt-plugins-reference/) | The STT plugins of OpenVoiceOS |

## Credits

- [whisper.cpp](https://github.com/ggerganov/whisper.cpp), the inference engine
- [OpenAI Whisper](https://github.com/openai/whisper), the models
- [pywhispercpp](https://github.com/absadiki/pywhispercpp), the Python binding
- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager), which loads the plugin

## License

[Apache-2.0](LICENSE)
