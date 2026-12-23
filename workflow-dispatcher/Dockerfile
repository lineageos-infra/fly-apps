FROM alpine:3.25

WORKDIR /app
RUN apk add --no-cache py3-cryptography py3-jwt py3-requests py3-yaml

COPY config.yml run.py ./

CMD ["python", "-u", "run.py"]
