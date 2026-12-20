# Placeholder image: replace the base image and the app stage with the real application.
FROM debian:bookworm-slim

RUN useradd --create-home --uid 10001 app
WORKDIR /app
COPY --chown=app:app docker/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod 0755 /usr/local/bin/entrypoint.sh

USER 10001:10001
ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["serve"]
