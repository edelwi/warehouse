#!/bin/sh
docker compose \
    -f docker-compose.yml \
    -f infra/docker-compose.kafka.yml \
    -f infra/docker-compose.db.yml up --build