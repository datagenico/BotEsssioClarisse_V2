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

# Copy the entrypoint script
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

# Cloud Run requires the app to listen on the port specified by the PORT environment variable
# Default to 8080 for Cloud Run
ENV PORT=8080

# Expose port 8080 for Cloud Run
EXPOSE 8080

# Run the application using the entrypoint script
ENTRYPOINT ["/app/entrypoint.sh"]
