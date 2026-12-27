package main

import (
	"encoding/json"
	"nightcap/eq-launcher/internal/manifest"
	"nightcap/eq-launcher/internal/preflight"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// Set NIGHTCAP_TARGET_CANDIDATE to exercise the staged x86 build and real skin.
func TestTargetDetailsCandidate(t *testing.T) {
	root := os.Getenv("NIGHTCAP_TARGET_CANDIDATE")
	if root == "" {
		t.Skip("requires generated RoF2 target skin and built x86 proxy")
	}
	read := func(name string) []byte {
		t.Helper()
		if !manifest.GameAssetPath(name) {
			t.Fatalf("launcher rejects asset path %s", name)
		}
		data, err := os.ReadFile(filepath.Join(root, filepath.FromSlash(name)))
		if err != nil {
			t.Fatal(err)
		}
		return data
	}
	if err := preflight.CheckProxyCatalog(read("dinput8.dll"), read(preflight.CatalogPath)); err != nil {
		t.Fatal(err)
	}
	skin := read("uifiles/nightcap/equi_targetwindow.xml")
	if err := validateNativeSkin(skin); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(string(skin), "<Pieces>NC_TargetDetails</Pieces>") {
		t.Fatal("target window omits the NPC detail label")
	}
}

func TestPrivateItemNotesCandidate(t *testing.T) {
	root := os.Getenv("NIGHTCAP_ITEM_NOTES_CANDIDATE")
	if root == "" {
		t.Skip("requires the generated item inspection skin")
	}
	const path = "uifiles/nightcap/equi_itemdisplay.xml"
	if !manifest.GameAssetPath(path) {
		t.Fatal("launcher rejects item display skin")
	}
	item, err := os.ReadFile(filepath.Join(root, filepath.FromSlash(path)))
	if err != nil {
		t.Fatal(err)
	}
	if err := validateNativeSkin(item); err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(string(item), "<Pages>NC_NotePage</Pages>") {
		t.Fatal("item window omits the private Notes tab")
	}
}

func TestGameplayAssetGenerationIsCompleteAndBoundToInputs(t *testing.T) {
	for _, required := range []string{"butcher.s3d",
		"butcher_obj.s3d",
		"cazicthule.s3d",
		"cazicthule_obj.s3d",
		"commons.s3d",
		"commons_obj.s3d",
		"ecommons_obj.s3d",
		"somnium.eqg",
		"everfrost.s3d",
		"everfrost_obj.s3d",
		"feerrott.s3d",
		"feerrott_obj.s3d",
		"freportw.s3d",
		"freportw_obj.s3d",
		"gfaydark.s3d",
		"gfaydark_obj.s3d",
		"innothule.s3d",
		"innothule_obj.s3d",
		"misty.s3d",
		"misty_obj.s3d",
		"nektulos.s3d",
		"nektulos_obj.s3d",
		"northkarana.s3d",
		"northkarana_obj.s3d",
		"nro.s3d",
		"nro_obj.s3d",
		"qey2hh1.s3d",
		"qey2hh1_obj.s3d",
		"qeynos2.s3d",
		"qeynos2_obj.s3d",
		"sro.s3d",
		"sro_obj.s3d",
		"steamfont.s3d",
		"steamfont_obj.s3d",
		"tox.s3d",
		"tox_obj.s3d",
		"global_chr.s3d",
		"global4_chr.s3d",
		"gequip.s3d",
		"uifiles/nightcap/equi_merchantwnd.xml",
		"uifiles/nightcap/equi_targetwindow.xml",
		"uifiles/nightcap/equi_itemdisplay.xml",
		"uifiles/nightcap/equi_bazaarsearchwnd.xml",
		"uifiles/nightcap/equi_tradeskillwnd.xml"} {
		found := false
		for _, name := range gameplayNames {
			if name == required {
				found = true
			}
		}
		if !found {
			t.Fatalf("required gameplay asset missing from signed release: %s", required)
		}
	}
	root := t.TempDir()
	client := t.TempDir()
	spells := []byte("original spells")
	if err := os.WriteFile(filepath.Join(client, "spells_us.txt"), spells, 0600); err != nil {
		t.Fatal(err)
	}
	audit := gameplayAudit{Schema: 1, Status: "generated_not_installed", SourceSpellsSHA256: manifest.Digest(spells), Files: map[string]gameplayFile{}}
	for _, name := range gameplayNames {
		data := []byte("fixture for " + name)
		if name == "dbstr_us.txt" {
			data = []byte("22200^1^Nightcap Recall^0\n22200^2^Nightcap Recall^0\n22200^4^Return to the East Commonlands tunnel hub. Cast time: 5 seconds. Reuse: 10 minutes. Your bind point is unchanged.^0\n")
		}
		if strings.HasSuffix(name, ".xml") {
			data = []byte(`<XML ID="EQInterfaceDefinitionLanguage"><Schema xmlns="EverQuestData" xmlns:dt="EverQuestDataTypes" /></XML>`)
		}
		path := filepath.Join(root, filepath.FromSlash(name))
		if err := os.MkdirAll(filepath.Dir(path), 0700); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(path, data, 0600); err != nil {
			t.Fatal(err)
		}
		audit.Files[name] = gameplayFile{Size: int64(len(data)), SHA256: manifest.Digest(data)}
	}
	writeAudit := func() {
		raw, err := json.Marshal(audit)
		if err != nil {
			t.Fatal(err)
		}
		if err = os.WriteFile(filepath.Join(root, "audit.json"), raw, 0600); err != nil {
			t.Fatal(err)
		}
	}
	writeAudit()
	data, err := loadGameplayAssets(root, filepath.Join(client, "eqgame.exe"))
	if err != nil || len(data) != len(gameplayNames) {
		t.Fatalf("expected complete generation: %d %v", len(data), err)
	}
	t.Run("tampered asset", func(t *testing.T) {
		path := filepath.Join(root, "mur.eqg")
		original, _ := os.ReadFile(path)
		if err := os.WriteFile(path, []byte("changed"), 0600); err != nil {
			t.Fatal(err)
		}
		if _, err := loadGameplayAssets(root, filepath.Join(client, "eqgame.exe")); err == nil {
			t.Fatal("accepted changed archive")
		}
		if err := os.WriteFile(path, original, 0600); err != nil {
			t.Fatal(err)
		}
	})
	t.Run("valid digest but missing Recall hotkey", func(t *testing.T) {
		const name = "dbstr_us.txt"
		path := filepath.Join(root, name)
		saved := audit.Files[name]
		raw := []byte("22200^6^unrelated^0\n")
		if err := os.WriteFile(path, raw, 0600); err != nil {
			t.Fatal(err)
		}
		audit.Files[name] = gameplayFile{Size: int64(len(raw)), SHA256: manifest.Digest(raw)}
		writeAudit()
		if _, err := loadGameplayAssets(root, filepath.Join(client, "eqgame.exe")); err == nil || !strings.Contains(err.Error(), "Recall") {
			t.Fatalf("expected Recall validation, got %v", err)
		}
		if err := os.WriteFile(path, data[name], 0600); err != nil {
			t.Fatal(err)
		}
		audit.Files[name] = saved
		writeAudit()
	})
	t.Run("source mismatch", func(t *testing.T) {
		audit.SourceSpellsSHA256 = manifest.Digest([]byte("other"))
		writeAudit()
		if _, err := loadGameplayAssets(root, filepath.Join(client, "eqgame.exe")); err == nil {
			t.Fatal("accepted different source spells")
		}
		audit.SourceSpellsSHA256 = manifest.Digest(spells)
		writeAudit()
	})
	t.Run("missing required file", func(t *testing.T) {
		saved := audit.Files["poknowledge_chr.txt"]
		delete(audit.Files, "poknowledge_chr.txt")
		writeAudit()
		if _, err := loadGameplayAssets(root, filepath.Join(client, "eqgame.exe")); err == nil {
			t.Fatal("accepted incomplete generation")
		}
		audit.Files["poknowledge_chr.txt"] = saved
		writeAudit()
	})
}

func TestNativeSkinRejectsGenericNamespaceRewrite(t *testing.T) {
	for _, source := range []string{
		`<XML xmlns:ns0="EverQuestData"><ns0:Schema /></XML>`,
		`<XML><Schema xmlns="EverQuestData" /></XML>`,
		`<XML><Schema xmlns="EverQuestData" xmlns:dt="wrong" /></XML>`,
		`<XML><Schema xmlns="EverQuestData" xmlns:dt="EverQuestDataTypes" />`,
	} {
		if validateNativeSkin([]byte(source)) == nil {
			t.Fatalf("accepted native-incompatible skin: %s", source)
		}
	}
}

func TestNativeSkinRequiresRealSchemaAndCompleteDocument(t *testing.T) {
	schema := `<Schema xmlns="EverQuestData" xmlns:dt="EverQuestDataTypes" />`
	for _, source := range []string{
		`<XML><!-- ` + schema + ` --></XML>`,
		`<XML><Wrapper>` + schema + `</Wrapper></XML>`,
		`<XML>` + schema + `</XML><`,
		`<XML>` + schema + `</XML><XML/>`,
		`<XML>` + schema + `<Wrong></XML>`,
		`<XML>` + schema + schema + `</XML>`,
	} {
		if validateNativeSkin([]byte(source)) == nil {
			t.Fatalf("accepted invalid skin structure: %s", source)
		}
	}
}

func TestNativeSkinAcceptsStockASCIIEncoding(t *testing.T) {
	source := `<?xml version="1.0" encoding="us-ascii" ?><XML ID="EQInterfaceDefinitionLanguage"><Schema xmlns="EverQuestData" xmlns:dt="EverQuestDataTypes" /></XML>`
	if err := validateNativeSkin([]byte(source)); err != nil {
		t.Fatal(err)
	}
}
