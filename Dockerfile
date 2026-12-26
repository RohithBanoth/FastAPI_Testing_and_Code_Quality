# Stage 1: Application Dependencies
FROM python:3.12-slim AS dependencies
WORKDIR /app
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -c requirements.txt fastapi pydantic uvicorn

# Stage 2: Testing
FROM dependencies AS tests
RUN python -m pip install --no-cache-dir -c requirements.txt pytest httpx2
COPY main.py schemas.py test_unit_main.py test_api.py ./
RUN python -m pytest -q test_unit_main.py test_api.py

# Stage 3: Bytecode Compilation and Runtime
FROM dependencies AS runtime
COPY --from=tests /app/main.py /app/schemas.py ./
RUN python -m py_compile main.py schemas.py
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
RUN useradd appuser
USER appuser
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]