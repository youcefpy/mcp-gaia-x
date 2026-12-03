# Use an official Python runtime as a parent image
FROM python:3.14-slim

# Set the working directory in the container
WORKDIR /app

COPY ./pyproject.toml .

# Install uv with pip
RUN pip install uv

# sync packages
RUN uv sync

# Copy the current directory contents into the container at /usr/src/app
COPY . .

# Make port 8000 available to the world outside this container (Optional, only for web apps)
EXPOSE 8000

# Run app.py when the container launches
CMD ["uv", "run", "mcp-gaia-x"]
