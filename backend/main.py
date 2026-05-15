import asyncio
import json
import os
from datetime import datetime
from typing import List, Dict

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from kafka import KafkaProducer, KafkaConsumer
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Real-Time Data Backend")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Kafka configuration
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_SECURITY_PROTOCOL = os.getenv("KAFKA_SECURITY_PROTOCOL", "PLAINTEXT")
KAFKA_USERNAME = os.getenv("KAFKA_USERNAME", "")
KAFKA_PASSWORD = os.getenv("KAFKA_PASSWORD", "")
TOPIC_EVENTS = os.getenv("KAFKA_TOPIC_EVENTS", "events")
TOPIC_AGGREGATED = os.getenv("KAFKA_TOPIC_AGGREGATED", "aggregated")
CONSUMER_GROUP = os.getenv("KAFKA_CONSUMER_GROUP", "backend-aggregated-consumer")

# In-memory store for latest aggregations
aggregated_store: List[Dict] = []
MAX_STORE_SIZE = 100

# Kafka producer configuration
producer_config = {
    'bootstrap_servers': KAFKA_BROKER.split(','),
    'value_serializer': lambda v: json.dumps(v).encode('utf-8'),
}

if KAFKA_SECURITY_PROTOCOL == "SASL_SSL":
    producer_config.update({
        'security_protocol': 'SASL_SSL',
        'sasl_mechanism': 'PLAIN',
        'sasl_plain_username': KAFKA_USERNAME,
        'sasl_plain_password': KAFKA_PASSWORD,
    })

producer = KafkaProducer(**producer_config)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.post("/event")
async def post_event(event: Dict):
    """Receive an event and produce it to Kafka."""
    try:
        # Add timestamp if not present
        if "timestamp" not in event:
            event["timestamp"] = datetime.utcnow().isoformat()

        producer.send(TOPIC_EVENTS, event)
        producer.flush()
        return {"status": "success", "event": event}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/data")
async def get_data():
    """Return last 100 aggregated events."""
    return aggregated_store


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Stream aggregated events to connected clients."""
    await websocket.accept()
    try:
        # Send existing data first
        for item in aggregated_store:
            await websocket.send_json(item)

        # Then keep connection open and send new aggregations as they arrive
        # In a real implementation, you'd have a separate consumer thread
        # that populates aggregated_store and notifies WebSocket clients
        while True:
            await asyncio.sleep(1)
            # Check for new data (simple polling approach)
            # In production, use a proper pub/sub or broadcast mechanism
    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")


# Background task to consume aggregated topic
async def consume_aggregated():
    """Consume from aggregated topic and update store."""
    consumer_config = {
        'bootstrap_servers': KAFKA_BROKER.split(','),
        'group_id': CONSUMER_GROUP,
        'value_deserializer': lambda v: json.loads(v.decode('utf-8')),
        'auto_offset_reset': 'latest',
    }

    if KAFKA_SECURITY_PROTOCOL == "SASL_SSL":
        consumer_config.update({
            'security_protocol': 'SASL_SSL',
            'sasl_mechanism': 'PLAIN',
            'sasl_plain_username': KAFKA_USERNAME,
            'sasl_plain_password': KAFKA_PASSWORD,
        })

    consumer = KafkaConsumer(TOPIC_AGGREGATED, **consumer_config)

    for message in consumer:
        aggregation = message.value
        aggregated_store.insert(0, aggregation)
        if len(aggregated_store) > MAX_STORE_SIZE:
            aggregated_store.pop()
        print(f"Received aggregation: {aggregation}")


@app.on_event("startup")
async def startup_event():
    """Start background consumer on startup."""
    asyncio.create_task(consume_aggregated())


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
