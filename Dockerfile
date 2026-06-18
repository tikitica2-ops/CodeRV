# 1. Official python runtime slim image for small foot-print and stability
FROM python:3.11-slim

# 2. Set working directory in container
WORKDIR /app

# 3. Prevent python from writing pyc files and buffer output to ensure real-time logging
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 4. Install system package utilities needed
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 5. Copy and install package requirements
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 6. Copy code files into the container
COPY . .

# 7. Expose default Streamlit port
EXPOSE 8501

# 8. Start Streamlit web server
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
