FROM python:3.13-alpine
ARG BUILD_VERSION=2.5.0
ARG BUILD_ARCH=aarch64
LABEL io.hass.version="${BUILD_VERSION}" io.hass.type="app" io.hass.arch="${BUILD_ARCH}"
WORKDIR /app
RUN pip install --no-cache-dir websockets==15.0.1
COPY server.py /app/
COPY www /app/www
COPY agent /app/agent
CMD ["python3", "-u", "/app/server.py"]
