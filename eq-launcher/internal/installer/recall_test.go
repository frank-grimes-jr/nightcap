package installer

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"nightcap/eq-launcher/internal/manifest"
	"nightcap/eq-launcher/internal/preflight"
)

const badCaption = "Unknown DB String 22200-2"
const button = "Page1Button11=E2340,@-1,0000000000000000,0,"

func TestRecallCaptions(t *testing.T) {
	keep := "[HotButtons]\r\n" + button + "My own label\r\n" +
		"Page1Button1=E451,@-1,0000000000000000,0," + badCaption + "\n" +
		button + "Unknown DB String 123-2\n[Socials]\n" + button + badCaption + "\n"
	for _, label := range []string{badCaption, "Unknown", "Ancient Attunement", "Unknown DB String 22200-1", ""} {
		raw := []byte(keep + "[HotButtons]\r\n" + button + label + "\r\n[HotButtons10]\nPage4Button7=E2340,@89,0000,0," + label)
		want := keep + "[HotButtons]\r\n" + button + "Nightcap Recall\r\n[HotButtons10]\nPage4Button7=E2340,@89,0000,0,Nightcap Recall"
		got := repairRecallLabels(raw)
		if string(got) != want || !bytes.Equal(repairRecallLabels(got), got) {
			t.Fatalf("incorrect repair for %q", label)
		}
	}
}

func TestRecallProfiles(t *testing.T) {
	dir := t.TempDir()
	root, err := os.OpenRoot(dir)
	if err != nil {
		t.Fatal(err)
	}
	defer root.Close()
	const prefix = "[HotButtons]\r\n" + button
	const original = prefix + badCaption
	for _, name := range []string{"First_Nightcap.ini", "Alt_NIGHTCAP.INI", "UI_First_Nightcap.ini", "Alt_Other.ini", "eqclient.ini"} {
		put(t, dir, name, original)
	}
	put(t, dir, "New_Nightcap.ini", "[HotButtons]\nPage1Button1=B0,@-1,0000,0,\n")
	for attempt := 0; attempt < 2; attempt++ {
		if err := repairRecallProfiles(root); err != nil {
			t.Fatal(err)
		}
		for _, name := range []string{"First_Nightcap.ini", "Alt_NIGHTCAP.INI"} {
			assertBytes(t, root, name, prefix+"Nightcap Recall")
			assertBytes(t, root, ".nightcap/recall/"+name+"."+manifest.Digest([]byte(original))+".bak", original)
		}
		for _, name := range []string{"UI_First_Nightcap.ini", "Alt_Other.ini", "eqclient.ini"} {
			assertBytes(t, root, name, original)
		}
		assertBytes(t, root, "New_Nightcap.ini", "[HotButtons]\nPage1Button1=B0,@-1,0000,0,\n")
	}
}

func TestRecallBackupConflictIsIsolated(t *testing.T) {
	dir := t.TempDir()
	root, err := os.OpenRoot(dir)
	if err != nil {
		t.Fatal(err)
	}
	defer root.Close()
	const raw = "[HotButtons]\n" + button + badCaption
	put(t, dir, "Alpha_Nightcap.ini", raw)
	put(t, dir, "Beta_Nightcap.ini", raw)
	backup := ".nightcap/recall/Alpha_Nightcap.ini." + manifest.Digest([]byte(raw)) + ".bak"
	put(t, dir, backup, "unrelated")
	if err := repairRecallProfiles(root); err == nil {
		t.Fatal("expected a backup conflict")
	}
	assertBytes(t, root, backup, "unrelated")
	assertBytes(t, root, "Alpha_Nightcap.ini", raw)
	assertBytes(t, root, "Beta_Nightcap.ini", "[HotButtons]\n"+button+"Nightcap Recall")
}

// Read the optional evidence inputs only. Exercise the write on a disposable
// copy and require byte-for-byte preservation outside the reported caption.
func TestRecallCapturedProfile(t *testing.T) {
	path, catalog := os.Getenv("NIGHTCAP_RECALL_INI"), os.Getenv("NIGHTCAP_RECALL_STRINGS")
	if path == "" || catalog == "" {
		t.Skip("optional local captured profile and generated string catalog")
	}
	raw, err := os.ReadFile(path)
	if err != nil || bytes.Count(raw, []byte(button+badCaption)) != 1 {
		t.Fatal("expected one reported Recall caption")
	}
	data, err := os.ReadFile(catalog)
	if err != nil {
		t.Fatal(err)
	}
	if err := preflight.CheckRecallStrings(data); err != nil {
		t.Fatal(err)
	}
	dir := t.TempDir()
	name := filepath.Base(path)
	put(t, dir, name, string(raw))
	root, err := os.OpenRoot(dir)
	if err != nil {
		t.Fatal(err)
	}
	defer root.Close()
	if err := repairRecallProfiles(root); err != nil {
		t.Fatal(err)
	}
	assertBytes(t, root, name, strings.Replace(string(raw), button+badCaption, button+"Nightcap Recall", 1))
}
