# Kunark patcher announcement

Signed game release 2026121701 leads Latest update with Kunark, its four quest
objectives, kill credit, final hail and the Instance Keeper correction. Reopen
the launcher or select Check for updates. Verify the title and that Previous
patches still starts with the December 12 Backstab fix. Installed desktop
confirmation remains open.

The source is eq-launcher/patch-notes.json. Go manifest and package suites
and seven publisher recovery tests passed. Build a temporary copy of
sign-notes.go inside eq-launcher to use its internal verifier. The local signer
reads the seed from stdin only. The hosted check needs no signing material.
The operator under /opt/nightcap/releases/kunark-patcher-20261217 retained
the previous channel and replaced only channel.json under the deployment lock.
Use a higher signed release for corrections. The public signature, 53 previous
entries and 150 unchanged assets were checked. See the two JSON receipts.
No server restart, database, client asset or desktop change.

Wiki review found the historical October ledger drift. The published Kunark
guide already describes these requirements and the keeper guide covers the
restored flow. No new gameplay or wiki change from this announcement.
