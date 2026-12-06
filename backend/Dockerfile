FROM python:3.12-slim
WORKDIR /app
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock
RUN useradd --create-home smartcart
COPY . .
USER smartcart
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
