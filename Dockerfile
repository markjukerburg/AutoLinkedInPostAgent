FROM python:3.11-slim

# Install Node.js for MCP server
RUN apt-get update && apt-get install -y \
    nodejs \
    npm \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Create volume for configuration
VOLUME ["/app/config"]

# Environment variables
ENV PYTHONUNBUFFERED=1

# Run the agent
CMD ["python", "main.py"]
