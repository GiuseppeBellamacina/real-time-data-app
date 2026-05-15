# PySpark Streaming Processor

## What it does

PySpark Structured Streaming job that:
- Reads events from Kafka topic "events"
- Computes 30-second tumbling window aggregations (count + average value)
- Writes results to Kafka topic "aggregated"

## Prerequisites

- Python 3.8+
- Java 11+ (OpenJDK)
- PySpark 3.5+
- Kafka broker (local or Confluent Cloud)

## How to run locally

### Option 1: With PySpark installed

```bash
cd spark_processor
cp .env.example .env
pip install -r requirements.txt
python processor.py
```

### Option 2: With Docker (recommended for local)

Use the docker-compose setup in `../docker/` which includes Spark.

```bash
cd docker
docker-compose up -d
# Then submit the streaming job to Spark:
docker-compose exec spark spark-submit \
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 \
  /spark-apps/processor.py
```

Note: You'll need to mount `spark_processor/` into the Spark container. See docker README.

## Deploy to Databricks Community Edition

### Step 1: Prepare the notebook

1. Go to [Databricks Community Edition](https://community.cloud.databricks.com/)
2. Create new notebook: Python
3. Copy contents of `processor.py` into the notebook
4. Remove the `if __name__ == "__main__":` block at the bottom
5. Replace `query.awaitTermination()` with `display(query)` to see output in notebook

### Step 2: Configure cluster

1. Create a new cluster (or use existing)
2. Runtime: Databricks Runtime 13.3 LTS or higher
3. Add configuration (Spark config):
   ```
   spark.sql.streaming.checkpointLocation /tmp/spark_checkpoint
   ```
4. Add environment variables in cluster configuration:
   - `KAFKA_BROKER`: Your Confluent Cloud bootstrap servers
   - `KAFKA_SECURITY_PROTOCOL`: `SASL_SSL`
   - `KAFKA_USERNAME`: Confluent API key
   - `KAFKA_PASSWORD`: Confluent API secret
   - `KAFKA_TOPIC_EVENTS`: `events`
   - `KAFKA_TOPIC_AGGREGATED`: `aggregated`

### Step 3: Attach and run

1. Attach notebook to cluster
2. Run all cells
3. The streaming query will start and display output in notebook

### Step 4: Monitor

- View streaming query progress in notebook output
- Check Spark UI for job details
- Monitor Kafka topic lag in Confluent Cloud

## Environment variables

| Variable | Description | Local | Databricks |
|----------|-------------|-------|------------|
| `KAFKA_BROKER` | Kafka bootstrap servers | `localhost:9092` | Confluent URL |
| `KAFKA_SECURITY_PROTOCOL` | Security protocol | `PLAINTEXT` | `SASL_SSL` |
| `KAFKA_USERNAME` | SASL username | (empty) | API Key |
| `KAFKA_PASSWORD` | SASL password | (empty) | API Secret |
| `KAFKA_TOPIC_EVENTS` | Input topic | `events` | `events` |
| `KAFKA_TOPIC_AGGREGATED` | Output topic | `aggregated` | `aggregated` |

## Window configuration

Current settings:
- Window size: 30 seconds
- Watermark delay: 30 seconds
- Output mode: update

To change window size, modify:
```python
window(col("event_timestamp"), "30 seconds")
```

## Common errors and fixes

### Spark cannot connect to Kafka
- Check KAFKA_BROKER is correct and reachable
- For Confluent Cloud: ensure SASL_SSL credentials are set
- Verify network connectivity from Databricks cluster to Kafka
- Check Kafka topic exists

### ClassNotFoundException for Kafka source
- Ensure spark-sql-kafka package is included
- For local: `--packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0`
- For Databricks: Kafka connector is pre-installed

### Checkpoint directory error
- Ensure `/tmp/spark_checkpoint` is writable
- For production, use durable storage (S3, DBFS)
- Set `spark.sql.streaming.checkpointLocation` in config

### No data output
- Verify events are being produced to "events" topic
- Check Spark streaming query is active (query.status)
- Look for errors in driver logs
- Increase watermark delay if late data is expected

### Memory issues
- Reduce parallelism or increase executor memory
- Tune `spark.sql.shuffle.partitions`
- Consider using reduce watermark delay

## Monitoring

- **Local**: Check console output for batch info
- **Databricks**: Use Spark UI (cluster → Spark UI) or notebook display
- **Metrics**: Query progress, input rate, processing time

## Stopping the job

- Local: Ctrl+C
- Databricks: Cancel notebook cell or stop cluster
