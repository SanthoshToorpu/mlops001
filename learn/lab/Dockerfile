FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY api.py export.py load.py ./
ARG VERSION=v1
RUN python export.py "$VERSION"
USER 10001
EXPOSE 8000
CMD ["uvicorn","api:app","--host","0.0.0.0","--port","8000","--no-access-log"]
