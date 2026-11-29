package explorer

import (
	"fmt"
	"html"
	"net/url"
	"regexp"
	"slices"
	"strings"
	"testing"

	"github.com/adewale/olsen/internal/database"
	"github.com/adewale/olsen/internal/testsupport"
)

// Exercise the rendered links through the production router. get is the
// repository's httptest helper, and both rows go through DB.InsertPhoto.
func TestAuditUnknownYearTimeline(t *testing.T) {
	db, err := database.Open(":memory:")
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { _ = db.Close() })
	testsupport.InsertPhotos(t, db,
		testsupport.NewPhoto().Build(),
		testsupport.NewPhoto().WithoutDate().Build(),
	)
	server := NewServer(db, "")
	page := func(path string) string {
		t.Helper()
		rec := get(t, server, path)
		if rec.Code != 200 {
			t.Fatalf("GET %s returned HTTP %d", path, rec.Code)
		}
		return rec.Body.String()
	}
	cardPattern := regexp.MustCompile(`href="/photo/(\d+)" class="photo-card"`)
	cards := func(body string) []string {
		var ids []string
		for _, match := range cardPattern.FindAllStringSubmatch(body, -1) {
			ids = append(ids, match[1])
		}
		slices.Sort(ids)
		return ids
	}
	for _, tc := range []struct {
		start   string
		label   string
		wantIDs []string
	}{
		{"/photos", "2024", []string{"1"}},
		{"/photos?year=2024", "2024", []string{"1", "2"}},
		{"/photos", "Unknown", []string{"2"}},
	} {
		t.Run(tc.start+"_"+tc.label, func(t *testing.T) {
			body := page(tc.start)
			// Match a single anchor. An empty href must remain observable.
			anchorPattern := fmt.Sprintf(`<a href="([^"]*)">\s*<span class="facet-label">\s*(?:<span class="facet-checkmark">✓</span>\s*)?<span>%s</span>\s*</span>\s*<span class="facet-count">(\d+)</span>`, regexp.QuoteMeta(tc.label))
			match := regexp.MustCompile(anchorPattern).FindStringSubmatch(body)
			if match == nil || match[2] != "1" {
				t.Fatalf("missing enabled Timeline row %s with count 1", tc.label)
			}
			base, err := url.Parse(tc.start)
			if err != nil {
				t.Fatal(err)
			}
			href := html.UnescapeString(match[1])
			target, err := base.Parse(href)
			if err != nil {
				t.Fatal(err)
			}
			after := cards(page(target.RequestURI()))
			t.Logf("start=%s cards=%v click=%s count=%s href=%q target=%s cards=%v", tc.start, cards(body), tc.label, match[2], href, target.RequestURI(), after)
			if !slices.Equal(after, tc.wantIDs) {
				t.Errorf("expected photo IDs %v after click, got %v", tc.wantIDs, after)
			}
		})
	}
	t.Run("direct_unknown_year", func(t *testing.T) {
		body := page("/photos?year=unknown")
		got := cards(body)
		rail := strings.Contains(body, `class="inspector-panel"`)
		t.Logf("GET /photos?year=unknown HTTP 200 cards=%v facet_rail=%t", got, rail)
		if !slices.Equal(got, []string{"2"}) {
			t.Errorf("direct unknown-year query expected only photo 2, got %v", got)
		}
		if !rail {
			t.Error("the undated photo has a supported camera, but the entire facet rail disappeared")
		}
	})
}
