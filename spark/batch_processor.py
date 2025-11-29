from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, to_timestamp
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DoubleType

# Define the schema for retail events
schema = StructType([
    StructField("event_time", StringType(), True),
    StructField("store_id", IntegerType(), True),
    StructField("product_id", StringType(), True),
    StructField("category", StringType(), True),
    StructField("transaction_type", StringType(), True),
    StructField("quantity", IntegerType(), True),
    StructField("unit_price", DoubleType(), True)
])

def create_spark_session():
    """Create Spark session with S3A configuration for MinIO."""
    spark = SparkSession.builder \
        .appName("RetailInventoryBatchProcessor") \
        .config("spark.jars.packages", 
                "org.apache.spark:spark-sql-kafka-0-10_2.12:3.4.1,"
                "org.apache.hadoop:hadoop-aws:3.3.4,"
                "com.amazonaws:aws-java-sdk-bundle:1.12.262,"
                "com.clickhouse:clickhouse-jdbc:0.4.6") \
        .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000") \
        .config("spark.hadoop.fs.s3a.access.key", "minioadmin") \
        .config("spark.hadoop.fs.s3a.secret.key", "minioadmin") \
        .config("spark.hadoop.fs.s3a.path.style.access", "true") \
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
        .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false") \
        .getOrCreate()
        
    spark.sparkContext.setLogLevel("WARN")
    return spark

def main():
    """Main batch processing function."""
    print("Starting Retail Inventory Batch Processor...")
    
    # Create Spark session
    spark = create_spark_session()
    
    try:
        # Read from ClickHouse
        print("Reading from ClickHouse table: retail.retail_events_realtime")
        # Note: Using read (batch) instead of readStream since we are reading from a table
        kafka_df = spark.read \
            .format("jdbc") \
            .option("url", "jdbc:clickhouse://clickhouse:8123/retail") \
            .option("dbtable", "retail_events_realtime") \
            .option("user", "default") \
            .option("password", "password123") \
            .option("driver", "com.clickhouse.jdbc.ClickHouseDriver") \
            .load()

        # Debug: Write raw data to console
        # Note: writeStream is for streaming DF, but kafka_df is now batch DF (read from JDBC)
        # So we should use show() or write to console?
        # Batch DF doesn't support writeStream.
        # We can just print count or show.
        print(f"Read {kafka_df.count()} rows from ClickHouse")
        kafka_df.show(5)
        
        # Data is already structured from ClickHouse, just need to cast if necessary
        # Schema is: event_time, store_id, product_id, category, transaction_type, quantity, unit_price
        processed_df = kafka_df
        
        # Data enrichment: Add derived metrics and time dimensions
        print("Enriching data with derived metrics...")
        from pyspark.sql.functions import dayofweek, hour, when
        
        enriched_df = processed_df \
            .withColumn("revenue", col("quantity") * col("unit_price")) \
            .withColumn("year", col("event_time").substr(1, 4).cast("int")) \
            .withColumn("month", col("event_time").substr(6, 2).cast("int")) \
            .withColumn("day", col("event_time").substr(9, 2).cast("int")) \
            .withColumn("hour_of_day", hour(col("event_time"))) \
            .withColumn("day_of_week", dayofweek(col("event_time"))) \
            .withColumn("is_weekend", 
                when((dayofweek(col("event_time")) == 1) | 
                     (dayofweek(col("event_time")) == 7), True).otherwise(False))
        
        # Data validation: Filter out invalid records
        print("Applying data quality checks...")
        validated_df = enriched_df.filter(
            (col("quantity") > 0) & 
            (col("unit_price") > 0) &
            (col("revenue") > 0)
        )
        
        # Write to MinIO as Parquet with partitioning by date
        print("Writing to MinIO (s3a://retail-lake/) with date partitioning...")
        validated_df.write \
            .mode("overwrite") \
            .partitionBy("year", "month", "day") \
            .parquet("s3a://retail-lake/")
        
        print("Batch processor finished.")
        print("Written partitioned data to s3a://retail-lake/")
        print("Partitioning by: year, month, day")
        print("Enrichments: revenue, time dimensions, is_weekend flag")
        
    except Exception as e:
        print(f"Error in batch processor: {e}")
        raise
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
