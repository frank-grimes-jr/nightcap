# Production AA content procedure

The production capture uses read-only transactions. It collects the four AA tables, the schema for all six content tables, the two target spell rows and the ring row at 990055 if present. It queries historical Hunter ownership only for the migration guard. It exports no character rows.

Run the following commands from the candidate checkout using a private workspace stage. The generated production-content preimages stay in that workspace.

```powershell
python docs/releases/thj-aa-completion/ops/rehearse_production_content.py capture --stage E:/EQ_Local_Dev/artifacts/thj-aa-production-content-20261205
python docs/releases/thj-aa-completion/ops/rehearse_production_content.py rehearse --stage E:/EQ_Local_Dev/artifacts/thj-aa-production-content-20261205
```

For the closed maintenance window, stage the following files in a restricted directory on the operator host.

- The three forward installers and `pool-rollback-after-play.sql`
- `content-manifest.json` and `content-rehearsal.json`
- `content-rollback-before-open.sql` and `content_operator.py`

Use the checked-in manifest and rehearsal receipt from this deployment, verify the staged files against the release manifest, and retain the stopped database backup. After the gateway and game have exited, import `content_operator` from the staged directory. Call `apply_closed(stage)` and retain its returned receipt. It records a local stopped-window checkpoint before the first mutation and verifies the complete targeted content, AA ownership, AA wallet and unrelated AA records after the three installers. The same stage supports retrying an interrupted installer. Run the normal paired cache rebuild and binary/client verification before opening admission.

Before reopening, `rollback_preopen(stage)` checks the stopped-window checkpoint, each target row and unchanged player AA state, and restores the exact production content that was captured. After a player-facing release, `rollback_closed(stage)` restores old-zone class masks and Combat Fury effects while retaining paid prices, saved rank identities and ring definitions. Pair a rollback with the appropriate binary, quest, client and cache state.
