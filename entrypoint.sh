#!/bin/bash
set -e

# Esperar a que la base de datos esté lista
echo "Esperando a la base de datos..."
while ! python -c "
import os
import dj_database_url
import psycopg2
db_url = os.getenv('BD')
if db_url:
    config = dj_database_url.parse(db_url)
    conn = psycopg2.connect(
        host=config['HOST'],
        port=config['PORT'],
        user=config['USER'],
        password=config['PASSWORD'],
        dbname=config['NAME']
    )
    conn.close()
" 2>/dev/null; do
    echo "Base de datos no disponible, esperando..."
    sleep 2
done
echo "Base de datos lista!"

# Ejecutar migraciones
echo "Aplicando migraciones..."
python manage.py migrate --noinput

# Recolectar archivos estáticos
echo "Recolectando archivos estáticos..."
python manage.py collectstatic --noinput

# Iniciar el servidor
echo "Iniciando servidor..."
exec python manage.py runserver 0.0.0.0:8000

