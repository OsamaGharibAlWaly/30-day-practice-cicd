package app

import (
	"encoding/json"
	"net/http"
	"os"
)

type Config struct {
	Port    string
	Version string
	Ready   bool
}

func ConfigFromEnv() Config {
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}
	version := os.Getenv("APP_VERSION")
	if version == "" {
		version = "dev"
	}
	ready := os.Getenv("FAIL_READY") != "true"
	if v := os.Getenv("READY"); v == "false" {
		ready = false
	}
	return Config{Port: port, Version: version, Ready: ready}
}

type statusResponse struct {
	Status  string `json:"status"`
	Project string `json:"project"`
	Version string `json:"version"`
	Check   string `json:"check"`
}

func NewMux(cfg Config) *http.ServeMux {
	mux := http.NewServeMux()
	mux.HandleFunc("/healthz", func(w http.ResponseWriter, _ *http.Request) {
		writeJSON(w, http.StatusOK, statusResponse{
			Status:  "ok",
			Project: "3",
			Version: cfg.Version,
			Check:   "liveness",
		})
	})
	mux.HandleFunc("/readyz", func(w http.ResponseWriter, _ *http.Request) {
		if !cfg.Ready {
			writeJSON(w, http.StatusServiceUnavailable, statusResponse{
				Status:  "not_ready",
				Project: "3",
				Version: cfg.Version,
				Check:   "readiness",
			})
			return
		}
		writeJSON(w, http.StatusOK, statusResponse{
			Status:  "ok",
			Project: "3",
			Version: cfg.Version,
			Check:   "readiness",
		})
	})
	mux.HandleFunc("/", func(w http.ResponseWriter, _ *http.Request) {
		writeJSON(w, http.StatusOK, map[string]string{
			"project": "3",
			"service": "go-distroless-demo",
			"version": cfg.Version,
		})
	})
	return mux
}

func writeJSON(w http.ResponseWriter, code int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(code)
	_ = json.NewEncoder(w).Encode(v)
}
