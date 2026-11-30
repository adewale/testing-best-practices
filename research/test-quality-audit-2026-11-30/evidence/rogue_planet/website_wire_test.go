package control

import (
	"encoding/xml"
	"testing"

	"github.com/adewale/rogue_planet/pkg/opml"
)

func TestExportedWebsiteAttribute(t *testing.T) {
	feeds := []opml.Feed{
		{Title: "Harbor Journal", FeedURL: "https://feeds.example/harbor.xml", WebURL: "https://harbor.example/journal/"},
		{Title: "Inland Journal", FeedURL: "https://feeds.example/inland.xml"},
	}
	doc, err := opml.Generate(feeds, opml.Metadata{Title: "Journals"})
	if err != nil {
		t.Fatal(err)
	}
	data, err := doc.Marshal()
	if err != nil {
		t.Fatal(err)
	}
	var wire struct {
		XMLName  xml.Name `xml:"opml"`
		Outlines []struct {
			Feed string  `xml:"xmlUrl,attr"`
			Site *string `xml:"htmlUrl,attr"`
		} `xml:"body>outline"`
	}
	if err := xml.Unmarshal(data, &wire); err != nil {
		t.Fatal(err)
	}
	if len(wire.Outlines) != 2 {
		t.Fatalf("got %d outlines, want 2", len(wire.Outlines))
	}
	seen := map[string]bool{}
	for _, outline := range wire.Outlines {
		seen[outline.Feed] = true
		site := "<absent>"
		if outline.Site != nil {
			site = *outline.Site
		}
		t.Logf("wire xmlUrl=%q htmlUrl=%q", outline.Feed, site)
		switch outline.Feed {
		case "https://feeds.example/harbor.xml":
			if site != "https://harbor.example/journal/" {
				t.Errorf("Harbor website = %q, want https://harbor.example/journal/", site)
			}
		case "https://feeds.example/inland.xml":
			if outline.Site != nil && *outline.Site != "" {
				t.Errorf("Inland has no website, got %q", *outline.Site)
			}
		default:
			t.Errorf("unexpected feed URL %q", outline.Feed)
		}
	}
	if !seen["https://feeds.example/harbor.xml"] || !seen["https://feeds.example/inland.xml"] {
		t.Errorf("missing subscription: %v", seen)
	}
}
