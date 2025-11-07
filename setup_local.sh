#!/bin/bash
# Script to setup and run Workforce Management System locally
# This script sets up the local development environment

# Color codes for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Workforce Management System - Local Setup${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Step 1: Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Step 2: Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Step 3: Upgrade pip
echo -e "${YELLOW}Upgrading pip...${NC}"
pip install --upgrade pip --quiet
echo -e "${GREEN}✓ Pip upgraded${NC}"

# Step 4: Install dependencies
echo -e "${YELLOW}Installing Python dependencies (this may take a few minutes)...${NC}"
pip install -r requirements.txt --quiet
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Step 5: Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Creating .env file from template...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${RED}⚠ Please edit .env file with your configuration before proceeding${NC}"
    echo -e "${YELLOW}Press Enter after editing .env file...${NC}"
    read
else
    echo -e "${GREEN}✓ .env file exists${NC}"
fi

# Step 6: Check PostgreSQL connection
echo -e "${YELLOW}Checking database connection...${NC}"
python -c "
import os
from dotenv import load_dotenv
import psycopg2

load_dotenv()

try:
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=os.getenv('DB_PORT', '5432'),
        database=os.getenv('DB_NAME', 'workforce_db'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', 'postgres123')
    )
    conn.close()
    print('✓ Database connection successful')
except Exception as e:
    print(f'✗ Database connection failed: {e}')
    print('Please ensure PostgreSQL is running and credentials in .env are correct')
    exit(1)
"

if [ $? -ne 0 ]; then
    echo -e "${RED}Database connection failed. Please fix and try again.${NC}"
    exit 1
fi

# Step 7: Check Redis connection
echo -e "${YELLOW}Checking Redis connection...${NC}"
python -c "
import os
from dotenv import load_dotenv
import redis

load_dotenv()

try:
    r = redis.from_url(os.getenv('REDIS_URL', 'redis://localhost:6379/0'))
    r.ping()
    print('✓ Redis connection successful')
except Exception as e:
    print(f'✗ Redis connection failed: {e}')
    print('Please ensure Redis is running')
    exit(1)
"

if [ $? -ne 0 ]; then
    echo -e "${RED}Redis connection failed. Please fix and try again.${NC}"
    exit 1
fi

# Step 8: Create migrations
echo -e "${YELLOW}Creating database migrations...${NC}"
python manage.py makemigrations accounts
echo -e "${GREEN}✓ Migrations created${NC}"

# Step 9: Apply migrations
echo -e "${YELLOW}Applying database migrations...${NC}"
python manage.py migrate
echo -e "${GREEN}✓ Migrations applied${NC}"

# Step 10: Create superuser
echo -e "${YELLOW}Do you want to create a superuser? (y/n)${NC}"
read create_superuser
if [ "$create_superuser" = "y" ]; then
    python manage.py createsuperuser
    echo -e "${GREEN}✓ Superuser created${NC}"
fi

# Step 11: Collect static files
echo -e "${YELLOW}Collecting static files...${NC}"
python manage.py collectstatic --noinput --clear
echo -e "${GREEN}✓ Static files collected${NC}"

echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}✓ Setup completed successfully!${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${YELLOW}To start the development server, run:${NC}"
echo -e "${GREEN}  python manage.py runserver${NC}"
echo ""
echo -e "${YELLOW}To start Celery worker, run (in a new terminal):${NC}"
echo -e "${GREEN}  source venv/bin/activate${NC}"
echo -e "${GREEN}  celery -A workforce_mgmt worker --loglevel=info${NC}"
echo ""
echo -e "${YELLOW}To start Celery beat scheduler, run (in a new terminal):${NC}"
echo -e "${GREEN}  source venv/bin/activate${NC}"
echo -e "${GREEN}  celery -A workforce_mgmt beat --loglevel=info${NC}"
echo ""
echo -e "${YELLOW}Access the application at:${NC}"
echo -e "${GREEN}  Admin Panel: http://localhost:8000/admin${NC}"
echo -e "${GREEN}  API Docs: http://localhost:8000/swagger/${NC}"
echo ""
