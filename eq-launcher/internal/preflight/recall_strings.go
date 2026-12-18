package preflight

import (
	"bytes"
	"fmt"
)

const RecallName = "Nightcap Recall"

// CheckRecallStrings checks the General title, hotkey and description of rank
// 22200. Type 6 belongs to an unrelated poison with the same numeric ID.
func CheckRecallStrings(raw []byte) error {
	wanted := map[string]string{
		"1": RecallName,
		"2": RecallName,
		"4": "Return to the East Commonlands tunnel hub. Cast time: 5 seconds. Reuse: 10 minutes. Your bind point is unchanged.",
	}
	seen := map[string]bool{}
	for line := range bytes.SplitSeq(raw, []byte("\n")) {
		if !bytes.HasPrefix(line, []byte("22200^")) {
			continue
		}
		fields := bytes.Split(bytes.TrimSuffix(line, []byte("\r")), []byte("^"))
		kind := string(fields[1])
		expected, required := wanted[kind]
		if !required {
			continue
		}
		if seen[kind] || len(fields) != 4 || string(fields[2]) != expected || string(fields[3]) != "0" {
			return fmt.Errorf("conflicting or duplicate Recall string 22200/%s", kind)
		}
		seen[kind] = true
	}
	for _, kind := range []string{"1", "2", "4"} {
		if !seen[kind] {
			return fmt.Errorf("missing Recall string 22200/%s", kind)
		}
	}
	return nil
}
