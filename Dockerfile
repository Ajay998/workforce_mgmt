# Use official Python runtime as base image - Alpine for smaller image size
FROM python:3.11-slim

# Set environment variables to optimize Python behavior in containers
# Prevents Python from writing pyc files to disc
ENV PYTHONDONTWRITEBYTECODE=1
# Prevents Python from buffering stdout and stderr
ENV PYTHONUNBUFFERED=1

# Set work directory inside container
WORKDIR /app

# Install system dependencies required for PostgreSQL and other packages
RUN apt-get update && apt-get install -y \
    # PostgreSQL client libraries
    postgresql-client \
    # Build essentials for compiling Python packages
    gcc \
    # Python development headers
    python3-dev \
    # PostgreSQL development headers
    libpq-dev \
    # Networking tools for debugging
    netcat-traditional \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file first to leverage Docker cache
# This layer will only rebuild if requirements.txt changes
COPY requirements.txt /app/

# Upgrade pip to latest version for better dependency resolution
RUN pip install --upgrade pip

# Install Python dependencies from requirements file
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files into container
COPY . /app/

# Create directory for static files collection
RUN mkdir -p /app/staticfiles

# Create directory for media files (user uploads)
RUN mkdir -p /app/media

# Expose port 8000 for Django development server
EXPOSE 8000

# Copy and set permissions for entrypoint script
COPY ./entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

# Set entrypoint to run migrations and start server
ENTRYPOINT ["/app/entrypoint.sh"]
