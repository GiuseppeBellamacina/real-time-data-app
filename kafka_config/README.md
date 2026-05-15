# Kafka Topic Configuration

## What it does

Python script to create required Kafka topics:
- `events` - Raw events from Flutter app
- `aggregated` - Aggregated results from Spark

Works with both local Kafka (Docker) and Confluent Cloud.

## Prerequisites

- Python 3.8+
- Kafka broker accessible
- For Confluent Cloud: API key and secret

## How to run locally

```bash
cd kafka_config
cp .env.example .env
# Edit .env if needed (defaults work for local Docker)
pip install -r requirements.txt
python create_topics.py
```

## Deploy to Confluent Cloud

### Step 1: Create Confluent Cloud cluster

1. Go to [Confluent Cloud](https://confluent.cloud/)
2. Sign up for Free Tier
3. Create a cluster (Basic, Single Zone)
4. Wait for cluster to be ready

### Step 2: Get credentials

1. In Confluent Cloud console, go to Cluster → Overview
2. Copy Bootstrap servers
3. Go to Cluster → API credentials
4. Create a new API key (or use existing)
5. Copy API key and secret

### Step 3: Update .env

```bash
cd kafka_config
cp .env.example .env
```

Edit `.env`:
```
KAFKA_BROKER=<your-bootstrap-servers>
KAFKA_SECURITY_PROTOCOL=SASL_SSL
KAFKA_USERNAME=<your-api-key>
KAFKA_PASSWORD=<your-api-secret>
```

### Step 4: Create topics in Confluent Cloud

```bash
pip install -r requirements.txt
python create_topics.py
```

### Step 5: Update other services

Update `.env` files in `backend/`, `spark_processor/`, and `docker/` with the same Confluent Cloud credentials.

## Environment variables

| Variable | Description | Local | Confluent Cloud |
|----------|-------------|-------|-----------------|
| `KAFKA_BROKER` | Bootstrap servers | `localhost:9092` | `<your-bootstrap>` |
| `KAFKA_SECURITY_PROTOCOL` | Security protocol | `PLAINTEXT` | `SASL_SSL` |
| `KAFKA_USERNAME` | API key | (empty) | API key |
| `KAFKA_PASSWORD` | API secret | (empty) | API secret |
| `KAFKA_TOPIC_EVENTS` | Events topic name | `events` | `events` |
| `KAFKA_TOPIC_AGGREGATED` | Aggregated topic name | `aggregated` | `aggregated` |

## Common errors and fixes

### No brokers available
- Check KAFKA_BROKER is correct
- Verify network connectivity
- For Confluent Cloud: ensure cluster is running
- Check API credentials are correct

### Topic already exists
- This is fine - script will skip existing topics
- To delete topics, use Confluent Cloud UI or `kafka-topics --delete`

### Authentication failed
- Verify API key and secret are correct
- Check that the key has ACL permissions for topic creation
- Regenerate API key if needed

### Connection timeout
- Check firewall/security groups
- For local: ensure Kafka is running
- For cloud: check VPC/network configuration

## Verify topics created

### Confluent Cloud
- Go to Cluster → Topics
- You should see `events` and `aggregated`

### Local Docker
```bash
docker exec kafka kafka-topics --bootstrap-server localhost:9092 --list
```

## Cleanup

To delete topics (if needed):

```python
# Modify create_topics.py to delete instead
admin.delete_topics([topic1, topic2])
```

Or use Confluent Cloud UI / kafka-topics CLI.
