FROM python:3.10.13-slim

ARG port=12000
ENV PORT $port
RUN echo $port

WORKDIR /src

# Copy requirements.txt before installing
COPY requirements.txt /src/
COPY setup_roberta.py /src/

# Copy and install requirements
RUN pip install -r requirements.txt
RUN python setup_roberta.py

# Copy the script and data into the container
COPY app /src/app/

# Command to run the FastAPI application using uvicorn
CMD uvicorn app.main:app --host 0.0.0.0 --port $PORT --reload
