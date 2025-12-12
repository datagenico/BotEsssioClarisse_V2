# Use official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Copy the backend requirements file
COPY backend/requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire backend into the container
COPY backend/ .

# Expose port 8000
EXPOSE 8000

# Run the FastAPI application
CMD ["python", "main.py"]
