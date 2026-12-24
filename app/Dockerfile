From python:3.12-slim

RUN mkdir -p /home/app /home/demo
RUN apt-get update -y
COPY requirements.txt .
RUN pip install --no-compile -r requirements.txt

WORKDIR /home/app

# COPY main.py .

ENV PYTHONUNBUFFERED=1

CMD [ "python", "main.py" ]