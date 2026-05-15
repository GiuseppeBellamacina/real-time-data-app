from confluent_kafka.admin import AdminClient
from confluent_kafka import KafkaException
import os
from dotenv import load_dotenv

load_dotenv()

def get_kafka_config():
    """Build Kafka admin client configuration from environment."""
    broker = os.getenv("KAFKA_BROKER", "localhost:9092")
    security_protocol = os.getenv("KAFKA_SECURITY_PROTOCOL", "PLAINTEXT")
    username = os.getenv("KAFKA_USERNAME", "")
    password = os.getenv("KAFKA_PASSWORD", "")

    config = {
        'bootstrap.servers': broker,
    }

    if security_protocol == "SASL_SSL":
        config.update({
            'security.protocol': 'SASL_SSL',
            'sasl.mechanism': 'PLAIN',
            'sasl.username': username,
            'sasl.password': password,
        })
    elif security_protocol == "PLAINTEXT":
        config['security.protocol'] = 'PLAINTEXT'

    return config

def create_topics():
    """Create required Kafka topics."""
    admin_config = get_kafka_config()
    admin = AdminClient(admin_config)

    topics = [
        os.getenv("KAFKA_TOPIC_EVENTS", "events"),
        os.getenv("KAFKA_TOPIC_AGGREGATED", "aggregated")
    ]

    # Define topic specifications
    topic_specs = [
        {
            'topic': topic,
            'num_partitions': 3,
            'replication_factor': 1
        }
        for topic in topics
    ]

    try:
        # Create topics
        fs = admin.create_topics(topic_specs)

        # Wait for operation to complete
        for topic, f in fs.items():
            try:
                f.result()  # The result itself is None
                print(f"Topic '{topic}' created successfully")
            except KafkaException as e:
                if e.args[0].code() == 36:  # Topic already exists
                    print(f"Topic '{topic}' already exists")
                else:
                    print(f"Failed to create topic '{topic}': {e}")
    except Exception as e:
        print(f"Error creating topics: {e}")

if __name__ == "__main__":
    create_topics()
