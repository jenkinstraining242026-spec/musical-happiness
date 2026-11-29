# Socle standard de l'application Catalogue
FROM python:3.12-slim

ARG VERSION=dev
LABEL org.opencontainers.image.title="catalogue" \
      org.opencontainers.image.version="${VERSION}"

WORKDIR /app

# 1. Dépendances d'abord : cette couche reste en cache tant que requirements.txt ne change pas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. Code de l'application
COPY app.py catalogue.py sante.py VERSION ./

# 3. Sécurité : l'application ne tourne pas en root
RUN useradd --create-home --uid 1000 appli \
    && mkdir -p /journaux && chown appli /journaux   # TP 5 : dossier des journaux
USER appli

ENV APP_VERSION=${VERSION}
EXPOSE 5000
HEALTHCHECK --interval=10s --timeout=3s --retries=3 CMD ["python", "sante.py"]
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
