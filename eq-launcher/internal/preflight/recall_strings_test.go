package preflight

import (
	"strings"
	"testing"
)

func TestRecallStrings(t *testing.T) {
	const valid = "22200^6^Unrelated poison^0\r\n22200^1^Nightcap Recall^0\r\n22200^2^Nightcap Recall^0\r\n22200^4^Return to the East Commonlands tunnel hub. Cast time: 5 seconds. Reuse: 10 minutes. Your bind point is unchanged.^0\r\n"
	for _, raw := range []string{valid, strings.ReplaceAll(valid, "\r\n", "\n")} {
		if err := CheckRecallStrings([]byte(raw)); err != nil {
			t.Fatal(err)
		}
	}
	for _, raw := range []string{
		strings.Replace(valid, "Nightcap Recall", "Ancient Attunement", 1),
		strings.Replace(valid, "22200^2^Nightcap Recall^0\r\n", "", 1),
		strings.Replace(valid, "22200^4^", "22200^3^", 1),
		valid + "22200^1^Nightcap Recall^0\r\n",
		valid + "22200^2^Wrong^0\r\n",
	} {
		if CheckRecallStrings([]byte(raw)) == nil {
			t.Fatal("accepted stale, missing, conflicting or duplicate Recall strings")
		}
	}
}
