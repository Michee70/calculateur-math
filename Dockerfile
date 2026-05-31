# Use official Python image version 3.10 (lightweight)
FROM python:3.10-slim

# Create working directory inside container
WORKDIR /app

# Copy all project files into container
COPY . /app

# Install required libraries (Flask and SymPy)
RUN pip install flask sympy

# Expose port 5000 to access the application
EXPOSE 5000

# Command to run when container starts
CMD ["python", "app.py"]