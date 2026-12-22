From python:3.12-slim

RUN mkdir -p /home/app /home/demo
RUN apt-get update -y
RUN pip install --no-compile -r requirements.txt

WORKDIR /home/app

# COPY main.py .

CMD [ "python", "main.py" ]