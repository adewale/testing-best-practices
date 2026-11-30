package main

import (
	"database/sql"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
	"time"

	"github.com/adewale/rogue_planet/pkg/config"
	"github.com/adewale/rogue_planet/pkg/crawler"
	"github.com/adewale/rogue_planet/pkg/logging"
	"github.com/adewale/rogue_planet/pkg/repository"
)

func auditOK(t *testing.T, err error) {
	t.Helper()
	if err != nil {
		t.Fatal(err)
	}
}

func auditRead(t *testing.T, path string) string {
	t.Helper()
	b, err := os.ReadFile(path)
	auditOK(t, err)
	return string(b)
}

func auditRepository(t *testing.T, path string) *repository.Repository {
	t.Helper()
	r, err := repository.New(path)
	auditOK(t, err)
	return r
}

// Only the temporary database is changed. The trigger gives one rejected item
// on the first poll. Dropping it before the next poll restores normal writes.
func auditSQL(t *testing.T, path, statement string) {
	t.Helper()
	db, err := sql.Open("sqlite3", path)
	auditOK(t, err)
	defer db.Close()
	_, err = db.Exec(statement)
	auditOK(t, err)
}

type auditPoll struct {
	requestTag string
	status     int
}

type auditStep struct {
	State  string         `json:"state"`
	Action string         `json:"action,omitempty"`
	Facts  map[string]any `json:"facts"`
}

func auditSaveTrace(t *testing.T, name string, steps []auditStep) {
	t.Helper()
	dir := os.Getenv("ROGUE_TRACE_DIR")
	if dir == "" {
		return
	}
	trace := map[string]any{"source": "Loopback origin responses and independent SQLite repository reads", "steps": steps}
	b, err := json.MarshalIndent(trace, "", "  ")
	auditOK(t, err)
	auditOK(t, os.WriteFile(filepath.Join(dir, name+".json"), append(b, '\n'), 0600))
}

func TestAuditFeedRetry(t *testing.T) {
	const etag = `"revision-1"`
	const body = `<rss version="2.0"><channel><title>Witness feed</title><description>Two items</description>
<item><guid isPermaLink="false">alpha</guid><title>AuditItemAlpha</title></item>
<item><guid isPermaLink="false">beta</guid><title>AuditItemBeta</title></item></channel></rss>`
	wantIDs := []string{"alpha", "beta"}
	for _, tc := range []struct {
		name        string
		originTag   string
		rejectEntry bool
	}{
		{"healthy", etag, false},
		{"unconditional_retry", "", true},
		{"conditional_retry", etag, true},
	} {
		t.Run(tc.name, func(t *testing.T) {
			wire := make(chan auditPoll, 4)
			origin := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
				tag := r.Header.Get("If-None-Match")
				if tc.originTag != "" {
					w.Header().Set("ETag", tc.originTag)
				}
				if tc.originTag != "" && tag == tc.originTag {
					wire <- auditPoll{tag, http.StatusNotModified}
					w.WriteHeader(http.StatusNotModified)
					return
				}
				wire <- auditPoll{tag, http.StatusOK}
				w.Header().Set("Content-Type", "application/rss+xml")
				fmt.Fprint(w, body)
			}))
			defer origin.Close()

			dir := t.TempDir()
			cfg := config.Default()
			cfg.Database.Path = filepath.Join(dir, "planet.db")
			cfg.Planet.OutputDir = filepath.Join(dir, "public")
			r := auditRepository(t, cfg.Database.Path)
			_, err := r.AddFeed(t.Context(), origin.URL, "")
			auditOK(t, err)
			auditOK(t, r.Close())
			if tc.rejectEntry {
				auditSQL(t, cfg.Database.Path, `CREATE TRIGGER reject_beta BEFORE INSERT ON entries
					WHEN NEW.entry_id = 'beta' BEGIN SELECT RAISE(ABORT, 'temporary write rejection'); END`)
			}

			var ids []string
			steps := []auditStep{{State: "subscribed", Facts: map[string]any{"phase": "unfetched"}}}
			for poll := 1; poll <= 2; poll++ {
				if poll == 2 && tc.rejectEntry {
					auditSQL(t, cfg.Database.Path, "DROP TRIGGER reject_beta")
				}
				err := fetchFeedsWithCrawler(t.Context(), cfg, logging.New("warn"), crawler.NewForTesting())
				if err != nil && (poll != 1 || !tc.rejectEntry) {
					t.Fatal(err)
				}
				var response auditPoll
				select {
				case response = <-wire:
				default:
					t.Fatal("origin did not observe a poll")
				}
				r := auditRepository(t, cfg.Database.Path)
				feed, err := r.GetFeedByURL(t.Context(), origin.URL)
				auditOK(t, err)
				entries, err := r.GetRecentEntriesWithOptions(t.Context(), 7, false, "published")
				auditOK(t, err)
				auditOK(t, r.Close())
				ids = []string{}
				for _, e := range entries {
					ids = append(ids, e.EntryID)
				}
				slices.Sort(ids)
				t.Logf("poll %d: If-None-Match=%q HTTP=%d persisted_etag=%q stored_ids=%v feed_error_count=%d",
					poll, response.requestTag, response.status, feed.ETag, ids, feed.FetchErrorCount)
				if tc.originTag != "" {
					phase := "retryable"
					if feed.ETag == tc.originTag {
						phase = "acknowledged"
					}
					steps = append(steps, auditStep{
						State: fmt.Sprintf("poll%d_%s", poll, phase), Action: fmt.Sprintf("http%d", response.status),
						Facts: map[string]any{"phase": phase, "origin_ids": wantIDs, "stored_ids": ids},
					})
				}
			}
			if tc.originTag != "" {
				auditSaveTrace(t, tc.name, steps)
			}

			auditOK(t, generateSite(t.Context(), cfg))
			page := auditRead(t, filepath.Join(cfg.Planet.OutputDir, "index.html"))
			alpha := strings.Contains(page, "AuditItemAlpha")
			beta := strings.Contains(page, "AuditItemBeta")
			t.Logf("generated page contains alpha=%t beta=%t", alpha, beta)
			if !slices.Equal(ids, wantIDs) || !alpha || !beta {
				t.Errorf("after writes recovered, wanted both origin items in storage and the page; got %v", ids)
			}
		})
	}
}

func TestAuditPublication(t *testing.T) {
	const header = "<!doctype html><main>"
	const footer = "</main>"
	for _, tc := range []struct {
		name           string
		template       string
		canRenderEmpty bool
	}{
		{"empty_supported", `{{with .Entries}}{{(index . 0).Title}}{{else}}No stories{{end}}`, true},
		{"render_error", `{{(index .Entries 0).Title}}`, false},
	} {
		t.Run(tc.name, func(t *testing.T) {
			dir := t.TempDir()
			dbPath := filepath.Join(dir, "planet.db")
			output := filepath.Join(dir, "public")
			theme := filepath.Join(dir, "theme.html")
			ini := filepath.Join(dir, "planet.ini")
			auditOK(t, os.WriteFile(theme, []byte(header+tc.template+footer), 0600))
			configText := fmt.Sprintf("[planet]\nname = Witness\noutput_dir = %s\ntemplate = %s\n[database]\npath = %s\n", output, theme, dbPath)
			auditOK(t, os.WriteFile(ini, []byte(configText), 0600))
			const feedURL = "https://example.invalid/feed"
			r := auditRepository(t, dbPath)
			id, err := r.AddFeed(t.Context(), feedURL, "Local fixture")
			auditOK(t, err)
			now := time.Now()
			auditOK(t, r.UpsertEntry(t.Context(), &repository.Entry{
				FeedID: id, EntryID: "one", Title: "First story", Published: now, FirstSeen: now, Updated: now,
			}))
			auditOK(t, r.Close())

			opts := GenerateOptions{ConfigPath: ini, Output: io.Discard}
			index := filepath.Join(output, "index.html")
			auditOK(t, cmdGenerate(t.Context(), opts))
			before := auditRead(t, index)
			if before != header+"First story"+footer {
				t.Fatalf("initial publication: %q", before)
			}
			auditOK(t, cmdRemoveFeed(RemoveFeedOptions{URL: feedURL, Force: true, ConfigPath: ini, Output: io.Discard}))
			err = cmdGenerate(t.Context(), opts)
			after := auditRead(t, index)
			t.Logf("before=%q after=%q generate_error=%v", before, after, err)
			if tc.canRenderEmpty {
				auditOK(t, err)
				if after != header+"No stories"+footer {
					t.Errorf("successful publication on empty data: %q", after)
				}
				return
			}
			if err == nil || !strings.Contains(err.Error(), "index") {
				t.Fatalf("expected a template execution error, got %v", err)
			}
			if after != before {
				t.Errorf("failed generation replaced the last completed page with %q", after)
			}
		})
	}
}
