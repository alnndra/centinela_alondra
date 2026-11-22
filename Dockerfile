# Imagen de la API de CENTINELA (FastAPI + Graphviz + ODBC Driver 18)
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 ACCEPT_EULA=Y

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl gnupg graphviz fonts-dejavu-core unixodbc \
    && curl -fsSL https://packages.microsoft.com/keys/microsoft.asc \
       | gpg --dearmor -o /usr/share/keyrings/microsoft-prod.gpg \
    && curl -fsSL https://packages.microsoft.com/config/debian/12/prod.list \
       > /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends msodbcsql18 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

EXPOSE 8000
# Al arrancar: crea la base y aplica las migraciones (idempotente) y, si está vacía, carga las
# reglas de demostración (un fallo al sembrar no impide levantar la API). Las plataformas en la
# nube definen PORT; en local se usa 8000.
CMD ["sh", "-c", "centinela migrar && { centinela sembrar || true; } && exec uvicorn centinela.api.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
