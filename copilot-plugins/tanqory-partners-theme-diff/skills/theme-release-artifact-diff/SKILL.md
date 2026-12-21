---
name: theme-release-artifact-diff
description: Generate reproducible local file-level evidence for a Tanqory partner theme's release candidate by comparing two built directories or ZIP artifacts, detecting unsafe paths, ambiguous entries and content changes before upload or review.
---

# Theme release artifact diff

Use this workflow when a theme developer has an earlier artifact and a new build, and wants to know exactly what changed. The bundled program operates offline on the supplied directories or archives; it does not run theme code or access partner accounts.

1. Identify the baseline the developer wants to compare and the exact candidate they intend to upload. Use the built theme directory or ZIP rather than a repository root containing unrelated files. Paths inside a ZIP are relative to its archive root; a wrapper folder is therefore a real difference.
2. Locate the bundled [artifact comparator](scripts/compare_artifacts.py) relative to this skill and run with Python 3.10 or newer:

   ```sh
   python3 /absolute/path/to/compare_artifacts.py /path/to/baseline.zip /path/to/candidate
   ```

   The JSON output records both content fingerprints and sorted added/removed/changed paths with SHA-256 evidence and sizes. It ignores ZIP timestamps, compression and directory entries. Exit 0 means identical file contents and paths, 1 means differences, and 2 means an error such as a symbolic link, traversal path, duplicate entry, or case-insensitive path collision.
3. Review each change against the release work. Open only the relevant local source files if the developer has authorized access. Distinguish intentional differences from accidental drift, and preserve the report when asked. Do not infer the meaning or validity of an unfamiliar theme file from its path alone.
4. Match the candidate content fingerprint to the artifact actually uploaded later. A changed fingerprint requires a new comparison; it does not inherit the old report. This local diff is complementary to Tanqory's hosted theme checks, which have their own version IDs, validation and submission requirements. Any later install or submission requires separately authorized use of the Partners connector and the server's confirmation flow.

Try the synthetic [baseline](examples/baseline) and [candidate](examples/candidate) folders. They demonstrate one added, one removed and one changed file without a Tanqory session.
