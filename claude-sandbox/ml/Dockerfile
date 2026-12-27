# claude-sandbox の用途別イメージ（Python / uv の開発用。例: ml-playground）
# ビルド: docker build -t claude-sandbox-ml ~/dotfiles/claude-sandbox/ml
# 前提: 既定のイメージ claude-sandbox（claude-sandbox build）があること
FROM claude-sandbox

USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends rsync \
 && rm -rf /var/lib/apt/lists/*

# uv と Python はどの UID からも使えるように /opt に置く（claude-sandbox はホストの UID で起動する）
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/
ENV UV_PYTHON_INSTALL_DIR=/opt/uv-python \
    UV_LINK_MODE=copy
RUN uv python install 3.14 \
 && chmod -R a+rX /opt/uv-python
