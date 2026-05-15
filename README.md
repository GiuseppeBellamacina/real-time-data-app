# Real-Time Data Application

A full-stack real-time data processing pipeline with Flutter mobile frontend, FastAPI backend, Kafka message broker, and Spark streaming processor.

## Architecture

```mermaid
graph TD
    A[Flutter App] -->|REST + WebSocket| B[FastAPI Backend]
    B -->|Produce events| C[Apache Kafka]
    C -->|Consume stream| D[Spark Processor]
    D -->|Write aggregated| C
    C -->|Consume aggregated| B
    B -->|Push via WebSocket| A

    subgraph Local Docker
        C
        D
    end

    subgraph AWS EC2 Free Tier
        B
    end

    subgraph Confluent Cloud Free
        C
    end

    subgraph Databricks Community
        D
    end
```

## Project Structure

```
myapp/
├── flutter_app/         # Flutter mobile app (Dart)
├── backend/             # FastAPI backend (Python)
├── spark_processor/     # PySpark streaming job (Python)
├── kafka_config/        # Kafka topics creation script
├── docker/              # Docker Compose for local development
├── docs/                # Architecture documentation
└── README.md            # This file
```

## Quick Start (Local Development)

### Prerequisites

- Docker Desktop (with Docker Compose)
- Flutter SDK 3.0+
- Python 3.11+
- Java 11+ (for PySpark local testing)

### Step 1: Start Infrastructure

```bash
cd docker
cp .env.example .env
# Edit .env if needed (defaults work for local)
docker-compose up -d
```

This starts:
- Zookeeper (localhost:2181)
- Kafka (localhost:9092)
- Spark Master (localhost:8080)
- Spark Worker
- FastAPI Backend (localhost:8000)

### Step 2: Create Kafka Topics

```bash
cd kafka_config
cp .env.example .env
python create_topics.py
```

### Step 3: Start Backend (if not using Docker)

```bash
cd backend
cp .env.example .env
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Step 4: Start Spark Processor

```bash
cd spark_processor
cp .env.example .env
# For local testing with PySpark:
python processor.py
# For Databricks: see spark_processor/README.md
```

### Step 5: Run Flutter App

```bash
cd flutter_app
flutter pub get
flutter run
```

The app will connect to `http://localhost:8000` by default.

## Cloud Migration

### 1. Backend → AWS EC2

See [backend/README.md](./backend/README.md#deploy-to-aws-ec2)

Key steps:
- Build Docker image from `backend/Dockerfile`
- Push to Docker Hub or AWS ECR
- Launch t2.micro instance (Free Tier)
- Deploy and run container

Update Flutter config with EC2 public IP.

### 2. Kafka → Confluent Cloud

See [kafka_config/README.md](./kafka_config/README.md#deploy-to-confluent-cloud)

Key steps:
- Create Confluent Cloud cluster (Free Tier)
- Get bootstrap servers and API credentials
- Update `.env` with Confluent Cloud values
- Recreate topics in Confluent Cloud

Update backend and Spark configs to use Confluent Cloud broker.

### 3. Spark → Databricks Community Edition

See [spark_processor/README.md](./spark_processor/README.md#deploy-to-databricks)

Key steps:
- Upload `spark_processor/processor.py` as notebook
- Attach to cluster (Databricks Runtime 13.3+)
- Configure cluster environment variables
- Run notebook

## Service Documentation

- [Flutter App](./flutter_app/README.md)
- [FastAPI Backend](./backend/README.md)
- [Spark Processor](./spark_processor/README.md)
- [Kafka Configuration](./kafka_config/README.md)
- [Docker Setup](./docker/README.md)

## Environment Variables

Each service has its own `.env.example` file. Copy to `.env` and fill in the values.

**Never commit `.env` files** - they are gitignored.

## Development Workflow

1. Make changes to a service
2. Restart that service (or use `docker-compose restart <service>`)
3. Test with Flutter app or API calls
4. Commit code (not .env files)

## Troubleshooting

### Kafka connection refused
- Ensure Docker containers are running: `docker-compose ps`
- Check logs: `docker-compose logs kafka`
- Wait 30-60 seconds after `docker-compose up` for Kafka to be ready

### Spark UI not accessible
- Spark Master UI: http://localhost:8080
- If not responding, check: `docker-compose logs spark`

### Flutter cannot connect to backend
- Backend must be running on port 8000
- Check `backend/.env` has correct `KAFKA_BROKER`
- For local: `KAFKA_BROKER=localhost:9092`

### WebSocket not connecting
- Ensure backend WebSocket route is `/ws`
- Check browser console or Flutter debug logs
- Verify CORS is configured in backend

## License

MIT
