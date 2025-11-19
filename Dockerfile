FROM python:3.11-slim

LABEL maintainer="log-analyzer"
LABEL description="Nginx Log Analyzer CLI"

# Set working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/

# Create directories for logs and output
RUN mkdir -p /logs /output

# Set working directory to src
WORKDIR /app/src

# Make analyzer.py executable
RUN chmod +x analyzer.py

# Set entrypoint
ENTRYPOINT ["python", "analyzer.py"]

# Default command (shows help)
CMD ["--help"]
