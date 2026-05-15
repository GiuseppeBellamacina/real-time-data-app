# Architecture Documentation

## System Overview

This is a real-time data processing pipeline that ingests events, processes them in near-real-time, and displays aggregated metrics to mobile users.

## Data Flow

1. **Event Generation**: Flutter app sends events via HTTP POST to FastAPI backend
2. **Event Ingestion**: Backend produces events to Kafka topic `events`
3. **Stream Processing**: Spark Structured Streaming reads from `events`, computes 30-second tumbling window aggregations (count + average), writes to `aggregated` topic
4. **Result Consumption**: Backend consumes from `aggregated` topic and stores in memory
5. **Real-time Push**: Backend pushes aggregated results to connected Flutter clients via WebSocket
6. **Visualization**: Flutter app displays live chart of aggregated metrics

## Component Details

### Flutter App
- **State Management**: Riverpod
- **Charts**: fl_chart
- **HTTP**: Dio
- **WebSocket**: web_socket_channel
- **Screens**:
  - Home: Live line chart of aggregated values
  - Detail: Event history and statistics
  - Settings: API endpoint configuration

### FastAPI Backend
- **Framework**: FastAPI with async support
- **WebSocket**: Built-in WebSocket support
- **Kafka Producer**: kafka-python (confluent-kafka could be used for Confluent Cloud)
- **Kafka Consumer**: Separate thread consuming aggregated topic
- **In-memory store**: Latest 100 aggregated events for GET /data

### Apache Kafka
- **Local**: Docker Compose (cp-kafka:7.5.0)
- **Cloud**: Confluent Cloud Free Tier
- **Topics**:
  - `events` (raw events from app)
  - `aggregated` (30-second window aggregations)

### Apache Spark
- **Engine**: PySpark Structured Streaming
- **Local**: Docker (bitnami/spark:3.5)
- **Cloud**: Databricks Community Edition
- **Processing**:
  - Read from Kafka `events`
  - Parse JSON payload
  - Window: 30 seconds, tumbling
  - Aggregations: count, avg(value)
  - Write to Kafka `aggregated`

## Deployment Topology

```
┌─────────────┐
│   Flutter   │ Mobile / Web
└──────┬──────┘
       │ HTTPS + WSS
       ▼
┌─────────────┐
│  FastAPI    │ AWS EC2 (t2.micro)
│   Backend   │
└──────┬──────┘
       │ SASL/SSL
       ▼
┌─────────────┐
│ Confluent   │ Cloud (Free Tier)
│   Kafka     │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Databricks  │ Community Edition
│    Spark    │
└─────────────┘
```

## Local Development Topology

All services run in Docker Compose on a single host:

```
┌─────────────┐
│   Flutter   │ Host network
└──────┬──────┘
       │ http://localhost:8000
       ▼
┌─────────────┐
│  FastAPI    │ docker-compose
│   Backend   │
└──────┬──────┘
       │ localhost:9092
       ▼
┌─────────────┐
│   Kafka     │ docker-compose
└──────┬──────┘
       │
       ▼
┌─────────────┐
│    Spark    │ docker-compose
│  Streaming  │
└─────────────┘
```

## Scalability Considerations

- **Backend**: Stateless, can scale horizontally behind load balancer
- **Kafka**: Confluent Cloud handles scaling; partition strategy depends on throughput
- **Spark**: Databricks auto-scales clusters based on workload
- **Flutter**: Client-side, no scaling needed

## Security

- All cloud services use SASL/SSL encryption
- API keys and secrets stored in environment variables
- Backend exposed to internet only on HTTPS port (443 or 8000)
- Kafka brokers not exposed externally (backend connects from EC2)

## Monitoring

- **Spark UI**: http://localhost:8080 (local) or Databricks UI
- **Backend Health**: GET /health
- **Kafka**: Confluent Cloud Control Center or Kafdrop (local)
- **Logs**: Docker Compose logs, CloudWatch (EC2), Databricks logs

## Data Schema

### Event (produced by Flutter)
```json
{
  "event_type": "sensor_reading",
  "value": 42.5,
  "timestamp": "2025-05-15T10:30:00Z",
  "device_id": "device_001"
}
```

### Aggregation (consumed by backend, sent to Flutter)
```json
{
  "window_start": "2025-05-15T10:30:00Z",
  "window_end": "2025-05-15T10:30:30Z",
  "count": 150,
  "avg_value": 43.2
}
```

## Environment Variables

See each service's `.env.example` for complete list.

Key variables:
- `KAFKA_BROKER`: Kafka bootstrap servers
- `KAFKA_USERNAME`: SASL username (Confluent Cloud)
- `KAFKA_PASSWORD`: SASL password (Confluent Cloud)
- `KAFKA_SECURITY_PROTOCOL`: SASL_SSL for cloud, PLAINTEXT for local
- `BACKEND_URL`: Flutter config for API endpoint

## Future Enhancements

- Add authentication/authorization (JWT)
- Persist aggregations to database (PostgreSQL)
- Add more aggregation types (min/max/sum)
- Implement exactly-once processing semantics
- Add monitoring/alerting (Prometheus + Grafana)
- Implement graceful shutdown and error handling
- Add integration tests
