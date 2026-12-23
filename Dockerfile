FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir flask "psycopg[binary]"
COPY web_app.py .
EXPOSE 5000
CMD ["python", "web_app.py"]
