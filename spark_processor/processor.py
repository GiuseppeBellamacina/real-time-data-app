import os
import json
from datetime import datetime
from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, window, count, avg
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, TimestampType
from dotenv import load_dotenv

load_dotenv()

# Kafka configuration
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_SECURITY_PROTOCOL = os.getenv("KAFKA_SECURITY_PROTOCOL", "PLAINTEXT")
KAFKA_USERNAME = os.getenv("KAFKA_USERNAME", "")
KAFKA_PASSWORD = os.getenv("KAFKA_PASSWORD", "")
TOPIC_EVENTS = os.getenv("KAFKA_TOPIC_EVENTS", "events")
TOPIC_AGGREGATED = os.getenv("KAFKA_TOPIC_AGGREGATED", "aggregated")

# Spark session
spark = SparkSession.builder \
    .appName("RealtimeDataProcessor") \
    .getOrCreate()

# Set log level
spark.sparkContext.setLogLevel("WARN")

# Define schema for incoming events
event_schema = StructType([
    StructField("event_type", StringType(), True),
    StructField("value", DoubleType(), True),
    StructField("timestamp", StringType(), True),
    StructField("device_id", StringType(), True)
])

# Read from Kafka
kafka_df = spark \
    .readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", KAFKA_BROKER) \
    .option("subscribe", TOPIC_EVENTS) \
    .option("startingOffsets", "latest") \
    .option("failOnDataLoss", "false")

if KAFKA_SECURITY_PROTOCOL == "SASL_SSL":
    kafka_df = kafka_df \
        .option("kafka.security.protocol", "SASL_SSL") \
        .option("kafka.sasl.mechanism", "PLAIN") \
        .option("kafka.sasl.jaas.config",
                f'org.apache.kafka.common.security.plain.PlainLoginModule required username="{KAFKA_USERNAME}" password="{KAFKA_PASSWORD}";')

# Parse JSON value
parsed_df = kafka_df \
    .selectExpr("CAST(value AS STRING) as json_str") \
    .select(from_json(col("json_str"), event_schema).alias("data")) \
    .select("data.*") \
    .withColumn("event_timestamp", col("timestamp").cast(TimestampType()))

# Apply 30-second tumbling window aggregation
aggregated_df = parsed_df \
    .withWatermark("event_timestamp", "30 seconds") \
    .groupBy(
        window(col("event_timestamp"), "30 seconds")
    ) \
    .agg(
        count("*").alias("count"),
        avg("value").alias("avg_value")
    ) \
    .select(
        col("window.start").alias("window_start"),
        col("window.end").alias("window_end"),
        col("count"),
        col("avg_value")
    )

# Convert to JSON for Kafka output
output_df = aggregated_df \
    .selectExpr("to_json(struct(*)) AS value")

# Write to Kafka
query = output_df \
    .writeStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", KAFKA_BROKER) \
    .option("topic", TOPIC_AGGREGATED) \
    .option("checkpointLocation", "/tmp/spark_checkpoint") \
    .outputMode("update") \
    .start()

print("Spark streaming job started. Waiting for data...")
query.awaitTermination()
