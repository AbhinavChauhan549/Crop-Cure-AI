FROM python:3.11-slim

# Avoid prompts during apt setup
ENV DEBIAN_FRONTEND=noninteractive

# System dependencies (minimal - just what Streamlit needs)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Create necessary directories
RUN mkdir -p models data/chroma_db data/knowledge_base logs

# Expose Streamlit port
EXPOSE 8501

# Set environment variables for Streamlit
ENV STREAMLIT_SERVER_PORT=8501
ENV STREAMLIT_SERVER_HEADLESS=true
ENV STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# Default command - run the app
# Make sure GOOGLE_API_KEY is set in the runtime environment
CMD ["streamlit", "run", "src/ui/streamlit_app.py", "--server.headless", "true"]