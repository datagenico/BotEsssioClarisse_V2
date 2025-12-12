# Frontend-only Dockerfile for Render
FROM node:18-alpine

WORKDIR /app

# Copy entire frontend folder
COPY frontend .

# Install dependencies
RUN npm ci

# Build Next.js
RUN npm run build

# Expose port
EXPOSE 3000

# Start Next.js
CMD ["npm", "run", "start"]
