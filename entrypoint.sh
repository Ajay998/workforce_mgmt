#!/bin/bash

# Entrypoint script for Django application initialization
# This script ensures database is ready and runs migrations before starting the server

# Exit immediately if a command exits with a non-zero status
set -e

# Color codes for better readability in logs
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Starting Workforce Management System...${NC}"

# Wait for PostgreSQL database to be ready
echo -e "${YELLOW}Waiting for PostgreSQL database...${NC}"
while ! nc -z db 5432; do
  sleep 0.1
done
echo -e "${GREEN}PostgreSQL database is ready!${NC}"

# Wait for Redis to be ready
echo -e "${YELLOW}Waiting for Redis...${NC}"
while ! nc -z redis 6379; do
  sleep 0.1
done
echo -e "${GREEN}Redis is ready!${NC}"

# Run database migrations to create/update database schema
echo -e "${YELLOW}Applying database migrations...${NC}"
python manage.py migrate --noinput
echo -e "${GREEN}Database migrations completed!${NC}"

# Collect static files for production deployment
echo -e "${YELLOW}Collecting static files...${NC}"
python manage.py collectstatic --noinput --clear
echo -e "${GREEN}Static files collected!${NC}"

# Create superuser if it doesn't exist (for initial setup)
echo -e "${YELLOW}Creating superuser if not exists...${NC}"
python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
# Check if superuser exists, create if not
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@workforcemgmt.com', 'admin123')
    print('Superuser created: username=admin, password=admin123')
else:
    print('Superuser already exists')
END
echo -e "${GREEN}Superuser check completed!${NC}"

echo -e "${GREEN}Starting Django application...${NC}"

# Execute the command passed to the entrypoint (from docker-compose)
exec "$@"
