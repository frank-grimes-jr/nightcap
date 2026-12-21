# Evidence checker

These files preserve the original source-tree checker and tests for inspection. They expect a matching game checkout including its server code, study inputs and release records. The engineering branch is a separate publication. Its standalone study verifier and plugin tests are documented in the branch README.

In a separate authorized source checkout, the register belongs in docs/qa/pipeline, the reviewer profiles in tools/nightcap_qa/profiles and this checker in tools/nightcap_qa. Missing targets, changed source or changed public-edition inputs should trigger review. Never replace expected digests to force a pass. Use check, report, candidate and brief to inspect a case. Keep actual observation exports and runtime snapshots outside public Git.
