FROM python:3.12-slim
WORKDIR /app
COPY distributed/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY distributed /app/distributed
USER 65534:65534
CMD ["uvicorn","distributed.app:app","--host","0.0.0.0","--port","8000"]
