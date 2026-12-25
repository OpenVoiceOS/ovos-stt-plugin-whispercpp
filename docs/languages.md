# Languages

<!-- agent-hint
covers: the language code that the plugin sends to the engine, automatic detection, leader languages
source: ovos_stt_plugin_whispercpp/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/models.md, docs/usage.md
-->

This page tells you which language the plugin asks the engine to transcribe.

## Selection

1. The plugin takes the `language` of the call. If the call gives none, it takes its own `lang`.
2. It changes the tag to lower case and keeps the part before the first `-`. `pt-BR` becomes `pt`.
3. If the engine lists that code, the plugin sends it. If not, the plugin sends `auto`.

With `auto`, the engine detects the language from the audio. An unsupported language gives no error.

In the `language` argument, use `-` to separate the parts of a tag. The plugin does not split `pt_BR`.

The base class of `ovos-plugin-manager` standardizes the `lang` value before step 2. It does not change the `language` argument. It changes `iw` to `he` and `jw` to `jv`. The engine lists `he`, but not `jv`, so `lang` set to `jw` gives `auto`.

The stable release 2.2.0 of `ovos-plugin-manager` also changes `tl` to `fil`, which the engine does not list, so `tl` gives `auto` too. The prerelease 2.12.5a1 keeps `tl`, which the engine lists. The [configuration presets](models.md) set `lang`, so this applies to them too. [Issue #31](https://github.com/OpenVoiceOS/ovos-stt-plugin-whispercpp/issues/31) tracks this problem.

To get detection for each call, give `language="auto"` to `execute`. The `transcribe` method is different, see [Use the plugin](usage.md).

The region has no effect. `pt-PT` and `pt-BR` send the same code.

## Leader languages

The plugin has a table of 99 language codes. The table feeds the [configuration presets](models.md). The engine gives its own list, which the plugin uses at run time. The Code column shows the result of step 2.

| Tag | Code | In the plugin table |
|---|---|---|
| pt-PT | `pt` | portuguese |
| pt-BR | `pt` | portuguese |
| es-CO | `es` | spanish |
| fr-FR | `fr` | french |
| it-IT | `it` | italian |
| de-DE | `de` | german |
| nl-NL | `nl` | dutch |
| da-DK | `da` | danish |
| kab | `kab` | no entry |
| hi-IN | `hi` | hindi |
| bn-IN | `bn` | bengali |
| mwr | `mwr` | no entry |

The plugin does not support Kabyle (`kab`) or Marwari (`mwr`). If the engine does not list the code, the plugin sends `auto`.

The [source of the plugin](../ovos_stt_plugin_whispercpp/__init__.py) holds the full table in `LANGUAGES`. The table writes Hebrew as `iw`, but the engine writes it as `he`. In the `language` argument, use `he`: with `iw`, the plugin sends `auto`. The table and the engine both write Javanese as `jw`, so `jv` also gives `auto`. This command prints the table from a clone:

```bash
sed -n '/LANGUAGES = {/,/}/p' ovos_stt_plugin_whispercpp/__init__.py
```

---
[← Prev](models.md) · [Home](index.md) · [Next →](usage.md)
