package app

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func do(t *testing.T, mux *http.ServeMux, path string) (*httptest.ResponseRecorder, statusResponse) {
	t.Helper()
	rec := httptest.NewRecorder()
	mux.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, path, nil))
	var body statusResponse
	if err := json.NewDecoder(rec.Body).Decode(&body); err != nil {
		t.Fatalf("decode %s body: %v", path, err)
	}
	return rec, body
}

func TestHealthzAlwaysOK(t *testing.T) {
	mux := NewMux(Config{Port: "8080", Version: "test", Ready: false})
	rec, body := do(t, mux, "/healthz")
	if rec.Code != http.StatusOK {
		t.Fatalf("healthz status = %d, want 200", rec.Code)
	}
	if body.Status != "ok" || body.Check != "liveness" {
		t.Fatalf("healthz body = %+v, want ok/liveness", body)
	}
}

func TestReadyzOKWhenReady(t *testing.T) {
	mux := NewMux(Config{Port: "8080", Version: "v1", Ready: true})
	rec, body := do(t, mux, "/readyz")
	if rec.Code != http.StatusOK {
		t.Fatalf("readyz status = %d, want 200", rec.Code)
	}
	if body.Status != "ok" || body.Version != "v1" {
		t.Fatalf("readyz body = %+v, want ok/v1", body)
	}
}

func TestReadyzNotReadyReturns503(t *testing.T) {
	mux := NewMux(Config{Port: "8080", Version: "v2", Ready: false})
	rec, body := do(t, mux, "/readyz")
	if rec.Code != http.StatusServiceUnavailable {
		t.Fatalf("readyz status = %d, want 503", rec.Code)
	}
	if body.Status != "not_ready" || body.Check != "readiness" {
		t.Fatalf("readyz body = %+v, want not_ready/readiness", body)
	}
}

func TestRootDescribesService(t *testing.T) {
	mux := NewMux(Config{Port: "8080", Version: "v9", Ready: true})
	rec := httptest.NewRecorder()
	mux.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/", nil))
	if rec.Code != http.StatusOK {
		t.Fatalf("root status = %d, want 200", rec.Code)
	}
	var body map[string]string
	if err := json.NewDecoder(rec.Body).Decode(&body); err != nil {
		t.Fatalf("decode root body: %v", err)
	}
	if body["project"] != "3" || body["version"] != "v9" {
		t.Fatalf("root body = %+v, want project 3 / version v9", body)
	}
}

func TestConfigFromEnvDefaults(t *testing.T) {
	t.Setenv("PORT", "")
	t.Setenv("APP_VERSION", "")
	t.Setenv("FAIL_READY", "")
	t.Setenv("READY", "")

	cfg := ConfigFromEnv()
	if cfg.Port != "8080" || cfg.Version != "dev" || !cfg.Ready {
		t.Fatalf("defaults = %+v, want port 8080 / version dev / ready", cfg)
	}
}

func TestConfigFromEnvFailReady(t *testing.T) {
	t.Setenv("PORT", "9000")
	t.Setenv("APP_VERSION", "v2")
	t.Setenv("FAIL_READY", "true")

	cfg := ConfigFromEnv()
	if cfg.Port != "9000" || cfg.Version != "v2" || cfg.Ready {
		t.Fatalf("config = %+v, want port 9000 / version v2 / not ready", cfg)
	}
}
