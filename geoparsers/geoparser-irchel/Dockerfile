FROM python:3.10.13-slim

ARG port=12000
ENV PORT $port
RUN echo $port

WORKDIR /app

# Copy and install requirements
RUN pip install geoparser
RUN python -m spacy download en_core_web_sm
RUN python -m geoparser download geonames

# Copy the script and data into the container
COPY app /app/

# Command to run the FastAPI application using uvicorn
CMD uvicorn app.main:app --host 0.0.0.0 --port $PORT --reload

