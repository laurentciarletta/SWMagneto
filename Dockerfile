FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
COPY requirements.lock.txt ./
RUN python -m pip install --no-cache-dir -r requirements.lock.txt && python -m pip check \
    && groupadd -g 10001 swmagneto && useradd -u 10001 -g 10001 -m swmagneto && chown 10001:10001 /app
COPY --chown=10001:10001 . /app/
USER 10001:10001
EXPOSE 8888
CMD ["python", "-m", "jupyterlab", "--ip=0.0.0.0", "--port=8888", "--no-browser"]
