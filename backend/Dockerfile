# Use official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the current directory contents into the container at /app
COPY . .

# Cloud Run requires the app to listen on the port specified by the PORT environment variable
# Default to 8080 for Cloud Run, but allow override
ENV PORT=8080

# Expose port 8080 for Cloud Run
EXPOSE 8080

# Run the application with uvicorn (FastAPI)
# Use the PORT environment variable
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}"]
