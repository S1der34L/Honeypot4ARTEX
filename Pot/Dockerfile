FROM python:3.12-alpine
WORKDIR /app
COPY app.py .
COPY data /data
ENV PORT=8000 PAYLOAD_DIR=/data
EXPOSE 8000
CMD ["python", "-u", "app.py"]
