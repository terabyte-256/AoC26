# Only this trusted Dockerfile is built by the evaluator, never participant Dockerfiles.
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl xz-utils \
    && rm -rf /var/lib/apt/lists/*
RUN curl --fail --location --silent --show-error \
    'https://ziglang.org/download/0.17.1/zig-x86_64-linux-0.17.1.tar.xz' \
    | tar -xJ -C /opt \
    && mv /opt/zig-x86_64-linux-0.17.1 /opt/zig
ENV PATH="/opt/zig:${PATH}"
