# 0095. Publish wiki guides with a separate game catalog

December 21, 2026. Published in `20261221-library-v1`.

## Decision

Keep one maintained source for every rule. Compose focused system guides and the
section index during the static build. Preserve existing article URLs and anchors.
Use the same browser search engine for the keyboard dialog and database page.

A private reader periodically joins allowlisted content with the current Loot
Finder snapshot and reviewed class, cultural recipe and deity definitions.
Use fixed 15-minute UTC triggers so capture duration does not accumulate
between refreshes. Publish the projection as one atomically replaced gzip file.
Limit the route to the wiki host. Search queries and filters run in the browser.

## Tradeoffs

A live SQL endpoint couples page views to the game database and adds an online
service to operate. A catalog embedded in each HTML release becomes stale between
guide edits. The selected design has a data transfer on first search and a delay
between a game edit and its appearance. The browser reuses the index across
filters and links and warns on old captures. Static pages and guide search can
survive a data outage. New eras and canonical class or recipe changes require a
reviewed reader refresh. See the [operator guide](../ops/wiki-library.md).
