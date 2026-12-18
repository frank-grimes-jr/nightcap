package installer

import (
	"bytes"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"regexp"

	"nightcap/eq-launcher/internal/manifest"
	"nightcap/eq-launcher/internal/preflight"
)

var (
	recallProfile = regexp.MustCompile(`(?i)^[a-z]+_nightcap\.ini$`)
	hotbarSection = regexp.MustCompile(`(?i)^\[HotButtons[0-9]*\]$`)
	// RoF2 saves AA buttons as E followed by family + 120. The string
	// lookup uses rank 22200 instead. Preserve icon, item fields and slot.
	recallButton = regexp.MustCompile(`(?i)^(Page[0-9]+Button[0-9]+=E2340,[^,]*,[^,]*,[^,]*,)(Unknown DB String 22200-[12]|Unknown|Ancient Attunement)?$`)
)

// No text decoding or INI reserialization. Preserve user captions, arbitrary
// bytes, mixed line endings and an absent final newline. Never create a button.
func repairRecallLabels(raw []byte) []byte {
	inBar := false
	lines := bytes.SplitAfter(raw, []byte("\n"))
	changed := false
	for i, line := range lines {
		body := bytes.TrimRight(line, "\r\n")
		if bytes.HasPrefix(body, []byte("[")) {
			inBar = hotbarSection.Match(body)
			continue
		}
		if inBar {
			if m := recallButton.FindSubmatchIndex(body); m != nil {
				b := append(bytes.Clone(body[:m[3]]), preflight.RecallName...)
				lines[i] = append(b, line[len(body):]...)
				changed = true
			}
		}
	}
	if !changed {
		return raw
	}
	return bytes.Join(lines, nil)
}

// RepairRecallHotkeys runs before RoF2 reads its saved captions. User profiles
// are local settings and never part of a downloaded manifest or rollback.
func (l *LaunchLease) RepairRecallHotkeys() error {
	root, err := os.OpenRoot(l.Directory())
	if err != nil {
		return err
	}
	defer root.Close()
	return repairRecallProfiles(root)
}

func repairRecallProfiles(root *os.Root) error {
	entries, err := fs.ReadDir(root.FS(), ".")
	if err != nil {
		return err
	}
	var failures []error
	for _, entry := range entries {
		name := entry.Name()
		if !recallProfile.MatchString(name) || !entry.Type().IsRegular() {
			continue
		}
		if err := repairRecallProfile(root, name); err != nil {
			failures = append(failures, err)
		}
	}
	return errors.Join(failures...)
}

func repairRecallProfile(root *os.Root, name string) error {
	before, err := readBounded(root, name, maxStateBytes)
	if err != nil {
		return err
	}
	after := repairRecallLabels(before)
	if bytes.Equal(before, after) {
		return nil
	}
	digest := manifest.Digest(before)
	backup := ".nightcap/recall/" + name + "." + digest + ".bak"
	if err := newBlob(root, backup, before); err != nil && !errors.Is(err, os.ErrExist) {
		return err
	}
	if err := verify(root, backup, int64(len(before)), digest); err != nil {
		return fmt.Errorf("verify Recall backup: %w", err)
	}
	if err := verify(root, name, int64(len(before)), digest); err != nil {
		return fmt.Errorf("profile changed during Recall repair: %w", err)
	}
	return replaceBlob(root, name, after, "recall-"+digest, 0)
}
