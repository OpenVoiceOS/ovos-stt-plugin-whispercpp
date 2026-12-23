# Use the plugin

<!-- agent-hint
covers: Python calls, audio format, HTTP server
source: ovos_stt_plugin_whispercpp/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/models.md, docs/languages.md
-->

This page shows how to call the plugin from Python and how to serve it over HTTP.

## Python

```python
from ovos_plugin_manager.utils.audio import AudioFile
from ovos_stt_plugin_whispercpp import WhispercppSTT

stt = WhispercppSTT(config={"model": "base", "lang": "pt-PT"})

with AudioFile("speech.wav") as source:
    audio = source.read()

text = stt.execute(audio)
detected = stt.execute(audio, language="auto")
```

`speech.wav` is your own recording.

| Member | What it does |
|---|---|
| `WhispercppSTT(config=...)` | Checks the model name and loads the model. |
| `execute(audio, language=None)` | Returns the transcript of an `AudioData` as a string. |
| `transcribe(audio, lang=None)` | Comes from the plugin manager base class. Returns a list with one pair of transcript and `1.0`. |
| `available_languages` | The set of language codes that the engine lists. It is an instance property. |

With `lang="auto"`, `transcribe` first asks the audio language detector that the caller attaches with `bind`. Without a detector, it takes the `lang` of the plugin.

If you give no `lang` in `config`, the plugin uses the language of the OpenVoiceOS session.

## Audio

The plugin passes the samples to the engine at the sample rate of the `AudioData`. It does not resample. Whisper reads audio at 16 kHz ([`SAMPLE_RATE` in the Whisper source](https://github.com/openai/whisper/blob/main/whisper/audio.py)), so give the plugin 16 kHz audio.

## HTTP server

[ovos-stt-http-server](https://github.com/OpenVoiceOS/ovos-stt-http-server) serves an STT plugin over HTTP. Its stable release requires `ovos-plugin-manager` below 1.0.0, which this plugin does not accept, so install the prerelease:

```bash
uv pip install --prerelease=allow ovos-stt-http-server ovos-stt-plugin-whispercpp
```

```bash
ovos-stt-server --engine ovos-stt-plugin-whispercpp
```

The server reads the `stt.ovos-stt-plugin-whispercpp` section of `mycroft.conf`. By default, it listens on all interfaces (`0.0.0.0`) on port 8080. Use `--host 127.0.0.1` to accept local requests only.

Send raw 16-bit mono PCM to the `/stt` route. Here `speech.raw` is your own audio at 16 kHz.

```bash
curl --data-binary @speech.raw 'http://localhost:8080/stt?lang=en&sample_rate=16000&sample_width=2'
```

The server replaces `lang=auto` before it calls the plugin. It takes the answer of a language detector, such as the `--lang-engine` plugin, else the configured language. So `lang=auto` does not start the detection of the Whisper engine when the engine lists the configured language.

---
[← Prev](languages.md) · [Home](index.md)
