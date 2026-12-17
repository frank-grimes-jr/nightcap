# The Road to Kunark live QA

December 17 supersedes the Classic release restriction below. Production
now permits earned Kunark access. See [verification and player checks](../../qa/kunark/release.md).

## December 12 baseline

The owner authorized live QA. Source `803faaa19` is on main and test. The
[LocalDev receipt](local-verified.json) and [production receipt](production-verified.json)
identify the exact release directories, manifests, binaries and independent checks.
Preserve the native inputs for the subsequent dungeon socket rollout.

The December 12 LocalDev restart was checked against the authenticated December 9
appearance release. Only service start times changed. The current world, 12 zone
workers, content, saved-state and market checks passed. Both successors retain the
appearance contract, item and spell caches, custom content and target-specific AA
policies. LocalDev retains 1,845 allowed ranks and production retains 2,112.

The earlier preparation failed on a non-traversable image directory before any
activation. The corrected image uses 0755 directories and 0644 quest files. The
installer verifies all quest files but passes only the two affected preimages
to Docker. All 22 operator tests and the 19 progression integration tests passed.
Each installation used a fresh stopped backup, six task rows, two quest files
and its own zone binary. Retain the signed client and reconnect normally.

[Player QA](README.md) remains open. Only Classic is release-ready. Kunark
requires reviewed spell and AA additions plus further progression policy before
global release. The source guide and Features and Recent changes cover the
quest. No command, home summary, numerical item or zone catalog changes are
needed. Public wiki publication remains separate.
