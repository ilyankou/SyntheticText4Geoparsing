FROM python:3.12-slim

ARG port=12002
ENV PORT $port
RUN echo $port

# Install Java
RUN apt-get update && apt-get install -y --no-install-recommends \
    openjdk-17-jdk \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Verify installations
RUN python3 --version && java -version

WORKDIR /src

# Copy requirements.txt before installing
COPY requirements.txt /src/

# Copy and install requirements
RUN pip install -r requirements.txt
RUN python -m nltk.downloader punkt_tab

# Copy the Stanford NER model files
COPY models /src/models/

# Copy the script and data into the container
COPY app /src/app/

# Command to run the FastAPI application using uvicorn
CMD uvicorn app.main:app --host 0.0.0.0 --port $PORT --reload

