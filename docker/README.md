# Docker Compose Configuration

## What it does

Orchestrates all local services:
- Zookeeper (Kafka dependency)
- Kafka broker
- Spark master + worker
- FastAPI backend

## Prerequisites

- Docker Desktop with Docker Compose
- At least 4GB RAM available for Docker

## How to start all services

```bash
cd docker
cp .env.example .env
# Edit .env if needed (defaults work)
docker-compose up -d
```

This will start all services in detached mode.

## How to check status

```bash
docker-compose ps
```

All services should show "Up" and healthy.

## How to view logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f kafka
docker-compose logs -f spark
docker-compose logs -f backend
```

## How to stop services

```bash
# Stop but keep containers
docker-compose stop

# Stop and remove containers
docker-compose down

# Stop, remove containers and volumes
docker-compose down -v
```

## Accessing services

- **Backend API**: http://localhost:8000
  - Health: http://localhost:8000/health
  - Docs: http://localhost:8000/docs (Swagger UI)
- **Spark Master UI**: http://localhost:8080
- **Kafka**: localhost:9092 (from host)
- **Zookeeper**: localhost:2181

## Create Kafka topics

After services are running:

```bash
cd kafka_config
python create_topics.py
```

## Submit Spark job

The Spark worker is ready to accept jobs. To submit the streaming processor:

```bash
# From host
docker-compose exec spark spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  /spark-apps/processor.py
```

Note: The `spark-apps` directory is mounted from `./spark-apps` relative to this docker-compose file. Place your `processor.py` there.

Alternatively, you can copy the processor into the container:

```bash
docker cp ../spark_processor/processor.py spark:/spark-apps/
docker-compose exec spark spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  /spark-apps/processor.py
```

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `KAFKA_BROKER` | `kafka:9092` | Internal Kafka address (Docker network) |
| `KAFKA_SECURITY_PROTOCOL` | `PLAINTEXT` | Security protocol |
| `KAFKA_TOPIC_EVENTS` | `events` | Input topic |
| `KAFKA_TOPIC_AGGREGATED` | `aggregated` | Output topic |
| `KAFKA_CONSUMER_GROUP` | `backend-aggregated-consumer` | Consumer group ID |

## Network

All services are on the `appnet` bridge network and can communicate using service names:
- Backend connects to Kafka at `kafka:9092`
- Spark connects to Kafka at `kafka:9092`

## Troubleshooting

### Services not starting
- Check Docker Desktop is running
- Ensure ports 8000, 8080, 9092, 2181 are not in use
- View logs: `docker-compose logs <service>`

### Kafka not ready
- Wait 30-60 seconds after `docker-compose up` for Kafka to initialize
- Check health: `docker-compose ps kafka`
- Restart if needed: `docker-compose restart kafka`

### Spark UI not accessible
- Spark may take a minute to start
- Check logs: `docker-compose logs spark`
- Ensure port 8080 is not blocked

### Backend cannot connect to Kafka
- Verify Kafka is healthy: `docker-compose ps kafka`
- Check backend logs for connection errors
- Ensure `KAFKA_BROKER=kafka:9092` in backend env

### Spark job fails with ClassNotFoundException
- Ensure `--packages` argument includes spark-sql-kafka connector
- Check package version matches Spark version (3.5.0)

## Resource limits

Default Docker settings may limit resources. Recommended:
- Memory: 6GB+
- CPUs: 4+

Adjust in Docker Desktop settings.

## Switching to Confluent Cloud

1. Update `backend/.env` with Confluent Cloud credentials
2. Update `spark_processor/.env` with Confluent Cloud credentials
3. Rebuild and restart backend: `docker-compose build backend && docker-compose up -d backend`
4. Run Spark job with updated config (see spark_processor/README.md)

Note: Spark container will need network access to Confluent Cloud (outbound HTTPS).

## Clean up

```bash
# Stop and remove everything
docker-compose down -v

# Also remove Docker images
docker-compose down --rmi all
```

## Production note

This docker-compose setup is for local development only. For production:
- Use managed Kafka (Confluent Cloud)
- Deploy backend to AWS EC2 (see backend/README.md)
- Deploy Spark to Databricks (see spark_processor/README.md)
