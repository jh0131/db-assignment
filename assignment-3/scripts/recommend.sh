docker compose up -d
for i in {1..30}; do
    if docker compose exec db psql -U postgres -d postgres -c "SELECT 1" > /dev/null 2>&1; then
        break
    fi
    sleep 1
done
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=postgres
export DB_USER=postgres
export DB_PASSWORD=postgres
uv run -m engine.recommend
docker compose down
