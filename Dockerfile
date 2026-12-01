# ---- Stage 1: build ----
FROM python:3.13-slim AS build
WORKDIR /src
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip wheel --no-cache-dir --wheel-dir /wheels .

# ---- Stage 2: runtime ----
FROM python:3.13-slim
LABEL org.opencontainers.image.source="https://github.com/uraza116/promdump" \
      org.opencontainers.image.description="Export Prometheus metrics to ML-ready Parquet" \
      org.opencontainers.image.licenses="MIT"
COPY --from=build /wheels /wheels
RUN pip install --no-cache-dir /wheels/*.whl \
    && rm -rf /wheels \
    && useradd --create-home --uid 1000 promdump
USER promdump
WORKDIR /data
ENTRYPOINT ["promdump"]
CMD ["--help"]