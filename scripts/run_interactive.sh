dev() {
    docker compose --env-file ./.env.dev --file ./compose/dev.yml "$@"
}

dev build backend
dev run --rm backend uv run -m engine.run_interactive
dev down
