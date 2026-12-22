From python:3.12-slim

RUN mkdir -p /home/app /home/demo
RUN apt-get update -y && apt-get install -y iputils-ping

WORKDIR /home/app

# COPY main.py .

CMD [ "python", "main.py" ]