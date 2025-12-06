#!/bin/bash
# Script para ejecutar tests en Docker

echo "🚀 Ejecutando tests en Docker..."
docker-compose exec web pytest starwars/tests.py -v --tb=short
