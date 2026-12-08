FROM docker.io/fleet-interview/fakelook:20261119
ENV SEED_ROOT="/alloc/data"
ENV ENV_DB_DIR="/alloc/data"
ENV CURRENT_DATE="2025-10-14"
ENV LOGGED_IN_NAME="Deborah Hamilton"
ENV LOGGED_IN_USER="deborah.hamilton@cultivacore.com"
ENV LOGGED_IN_EMAIL="deborah.hamilton@cultivacore.com"
ENV LOGGED_IN_USER_ID="24"
ENV SNAPSHOT_INTERVAL_MINUTES="0"
ENV SNAPSHOT_TOKEN=3f124758e99172b5cd6cbc30d4574952
COPY world /task/world
# The task's world: its history and the items of its request, written into the base database.
RUN python3 /task/world/build.py
COPY snapshot_server.py /task/snapshot_server.py
CMD ["sh", "-c", "python3 /task/snapshot_server.py & exec python3 /interview/bootstrap.py"]
