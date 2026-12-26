package gametunnel

import "testing"

func TestTwoWorldsOneLogin(t *testing.T) {
	g := Gateway{Target: "game", SingleTarget: "single"}
	unique := map[int]bool{}
	for _, id := range Ports() {
		if unique[id] {
			t.Fatal("duplicate wire ID", id)
		}
		unique[id] = true
		ip, port, ok := endpoint(id)
		host, n, err := g.route(id)
		if !ok || err != nil || port != n {
			t.Fatal(id, err)
		}
		if id > 10000 {
			if ip != "127.77.0.2" || host != "single" || n != id-10000 || n == 5998 {
				t.Fatal(id)
			}
		} else if ip != "127.77.0.1" || host != "game" || n != id {
			t.Fatal(id)
		}
	}
	if len(unique) != 67 {
		t.Fatal(len(unique))
	}
	for id := 0; id <= 65535; id++ {
		if allowed(id) != unique[id] {
			t.Fatal(id)
		}
	}
	g.SingleTarget = ""
	if _, _, err := g.route(19000); err == nil {
		t.Fatal("missing second world fell through")
	}
}
