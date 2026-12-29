# Tanqory Partners Theme Diff

Will an upgrade break a store's saved pages even when none of its template files changed? This Copilot skill checks the store's existing Tanqory content against the candidate component catalog. It traces each affected node back to a source file, JSON pointer, stable editor ID and the pages that use it.

Install from Tanqory's marketplace with Python 3.10+ available locally.

```sh
copilot plugin marketplace add tanqory/mcp-connectors
copilot plugin install tanqory-partners-theme-diff@tanqory
```

Ask Copilot to “Rehearse the Tanqory upgrade from ./saved to ./candidate. Which pages lose app blocks or product data? Check my proposed key renames without writing any files.” The Python tool uses only the standard library and reads JSON locally. No Tanqory login, upload or theme execution is required.

## Try the included store

Run from this plugin's directory.

```sh
cd skills/theme-release-artifact-diff
python3 -B scripts/test_upgrade.py
python3 scripts/theme_upgrade.py examples/upgrade/saved examples/upgrade/candidate
python3 scripts/theme_upgrade.py examples/upgrade/saved examples/upgrade/candidate --renames examples/upgrade/renames.json
```

Both example rehearsals intentionally exit 1. Only the candidate manifest changes.

| What changed | Effect on saved pages |
| --- | --- |
| Header setting `notice` became `message` | One shared value affects `index` and `product.bundle`. The cart overrides its header. The rename file proposes one JSON Patch move in the group file. |
| Feature no longer supplies its selected product to child blocks | The price loses product context on `index` only. The `product.bundle` route supplies its own product. |
| Feature stopped accepting `@app` | Both rating blocks lose their host. |
| Price no longer offers size `lg` | Two saved choices need a replacement. |

The first run reports six findings. The second has five unresolved findings and one proposed move. Restore the missing capabilities or explicitly migrate the affected content in a development copy before preview.

## Use your own build

- Supply a saved directory with `theme.manifest.json` (Tanqory v1), flat `templates/*.json` (contentVersion 2), referenced `groups/*.json`, and optional `config/settings.json`. Use the saved store documents to measure merchant impact. Stock templates measure only the bundled defaults.
- Supply the next build's directory containing `theme.manifest.json` for the same theme. Its templates never replace the store's documents in this rehearsal.
- Optionally supply a mapping such as `{"header":{"notice":"message"},"$theme":{"oldLogo":"logo"}}`. A move needs a retired source, a declared destination of the same type and no value already at that destination. Existing selections must still be available. No patch is applied.
- Exit 0 means no covered regression was found. Exit 1 means blocked findings or moves that need review. Exit 2 means inconclusive input. Check `global_settings_checked` for configuration coverage.

The tool evaluates active template bindings, placement, block hosts, route and ancestor context, declared fields, type changes and retired select/radio choices. It flags unrecognized saved fields for investigation. It cannot check rendering, dynamic data resolution, app availability, unused groups or hosted validation. Review the [skill instructions](skills/theme-release-artifact-diff/SKILL.md) before acting on a report.

The optional [file comparator](skills/theme-release-artifact-diff/scripts/compare_artifacts.py) remains available to verify directory or ZIP fingerprints after rehearsal.

[Support](https://tanqory.com/contact) · [Privacy](https://tanqory.com/legal/privacy) · [Terms](https://tanqory.com/legal/terms)
