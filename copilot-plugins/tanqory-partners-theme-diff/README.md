# Tanqory Partners Theme Diff

Compare two built theme artifacts in local development or CI. The bundled Python 3.10+ tool accepts directories and ZIPs, hashes the bytes of each file, produces content fingerprints and a sorted report of added, removed and changed files. It rejects ambiguous or unsafe paths and symbolic links without extracting archives. No account, dependency installation or network access is required.

From the plugin root, run the synthetic example:

```sh
python3 skills/theme-release-artifact-diff/scripts/compare_artifacts.py \
  skills/theme-release-artifact-diff/examples/baseline \
  skills/theme-release-artifact-diff/examples/candidate
```

The example exits 1 because it intentionally changes files. Exit 0 means content-equivalent artifacts, 1 means a detectable file difference, and 2 means an invalid artifact or I/O error. Directory and ZIP inputs compare at their given roots, and archive compression, order and timestamps are ignored.

This tool helps reviewers tie a local diff to an exact artifact. It does not evaluate Tanqory's hosted theme validation or submit anything for review. The separate [Tanqory Partners connector](https://docs.tanqory.com/connectors/) is available for approved hosted operations.

Support: support@tanqory.com. [Privacy](https://tanqory.com/legal/privacy) · [Terms](https://tanqory.com/legal/terms).
