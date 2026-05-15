# FastAPI Backend for Real-Time Data App

## What it does

FastAPI backend that:
- Accepts events via POST /event and produces to Kafka
- Serves aggregated data via GET /data
- Streams live aggregations via WebSocket /ws
- Health check endpoint at GET /health

## Prerequisites

- Python 3.11+
- Kafka broker (local or Confluent Cloud)
- Port 8000 available

## How to run locally

```bash
cd backend
cp .env.example .env
# Edit .env with your Kafka configuration (defaults work for local Docker)
pip install -r requirements.txt
python main.py
```

Backend will start at http://localhost:8000.

## Environment variables

| Variable | Description | Local | Confluent Cloud |
|----------|-------------|-------|-----------------|
| `KAFKA_BROKER` | Kafka bootstrap servers | `localhost:9092` | `<your-bootstrap>` |
| `KAFKA_SECURITY_PROTOCOL` | Security protocol | `PLAINTEXT` | `SASL_SSL` |
| `KAFKA_USERNAME` | SASL username | (empty) | API Key |
| `KAFKA_PASSWORD` | SASL password | (empty) | API Secret |
| `KAFKA_TOPIC_EVENTS` | Raw events topic | `events` | `events` |
| `KAFKA_TOPIC_AGGREGATED` | Aggregated topic | `aggregated` | `aggregated` |
| `KAFKA_CONSUMER_GROUP` | Consumer group ID | `backend-aggregated-consumer` | any unique ID |

## API Endpoints

- `GET /health` - Health check
- `POST /event` - Send event to Kafka
- `GET /data` - Get last 100 aggregations
- `WS /ws` - WebSocket for live aggregations

## Deploy to AWS EC2

### Step 1: Launch EC2 instance

- AWS Console → EC2 → Launch Instance
- Choose: Amazon Linux 2023 AMI (Free Tier eligible)
- Instance type: t2.micro
- Key pair: Create or select existing
- Security group: Allow inbound:
  - SSH (port 22) from your IP
  - Custom TCP (port 8000) from anywhere (or restrict to your IP)
- Launch instance

### Step 2: Build and push Docker image

```bash
# On your local machine
cd backend
docker build -t yourusername/realtime-backend:latest .
docker push yourusername/realtime-backend:latest
```

### Step 3: Pull and run on EC2

```bash
# SSH into EC2
ssh -i your-key.pem ec2-user@<ec2-public-ip>

# Install Docker
sudo yum update -y
sudo yum install docker -y
sudo service docker start
sudo usermod -a -G docker ec2-user
# Log out and back in

# Pull image
docker pull yourusername/realtime-backend:latest

# Create .env file
nano .env
# Paste your Confluent Cloud Kafka configuration

# Run container
docker run -d \
  --name backend \
  --env-file .env \
  -p 8000:8000 \
  yourusername/realtime-backend:latest
```

### Step 4: Update Flutter config

In Flutter app Settings, set backend URL to:
```
http://<ec2-public-ip>:8000
```

Or update `lib/config/app_config.dart` with the IP.

## Common errors and fixes

### Kafka connection refused
- Check KAFKA_BROKER is correct
- For Confluent Cloud: ensure SASL_SSL credentials are correct
- Verify network connectivity: `telnet <broker> 9092`
- Check security groups allow outbound to Kafka

### WebSocket not working
- Ensure backend is running and port 8000 is open
- Check CORS configuration in `main.py`
- Verify WebSocket URL in Flutter: `ws://<host>:8000/ws`

### Docker container exits immediately
- Check logs: `docker logs backend`
- Ensure .env file exists and has correct variables
- Verify Kafka broker is reachable from EC2

### High latency
- EC2 t2.micro has limited CPU; consider upgrading
- Check Kafka consumer lag
- Optimize Spark processing window size
