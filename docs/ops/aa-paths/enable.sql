-- Fresh NightcapSingle world database only. Require an empty membership table.
ALTER TABLE character_multiclass
    ADD COLUMN aa_class2 TINYINT UNSIGNED NOT NULL DEFAULT 0,
    ADD COLUMN aa_class3 TINYINT UNSIGNED NOT NULL DEFAULT 0,
    ADD CONSTRAINT chk_nightcap_aa_paths CHECK (
        class2 IS NULL AND class3 IS NULL AND
        aa_class2 BETWEEN 1 AND 16 AND aa_class3 BETWEEN 1 AND 16 AND
        aa_class2 <> aa_class3
    );
