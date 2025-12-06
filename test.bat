@echo off
REM Script para ejecutar tests en Docker (Windows)

echo Ejecutando tests en Docker...
docker-compose exec web pytest starwars/tests.py -v --tb=short
