package main

import (
	"log"
	"net/http"

	"project3/internal/app"
)

func main() {
	cfg := app.ConfigFromEnv()
	mux := app.NewMux(cfg)

	addr := ":" + cfg.Port
	log.Printf("project-3 listening on %s (version=%s ready=%t)", addr, cfg.Version, cfg.Ready)
	if err := http.ListenAndServe(addr, mux); err != nil {
		log.Fatal(err)
	}
}
