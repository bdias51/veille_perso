FROM python:3.12-slim

WORKDIR /app

# besoin du timezone pour le scheduler
ENV TZ=Europe/Paris
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/
COPY .env* ./

VOLUME /app/data

CMD ["python", "-m", "src.main"]
