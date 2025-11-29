from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
from datetime import datetime, timedelta

def create_spark_session():
    spark = SparkSession.builder \
        .appName("RetailBatchAnalytics") \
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

def calculate_accuracy(spark):
    print("Calculating Prediction Accuracy...")
    
    # Read predictions (latest)
    # Assuming predictions are in s3a://retail-lake/predictions/ (parquet)
    # We need to find the latest folder or read all and filter
    predictions_df = spark.read.parquet("s3a://retail-lake/predictions/*")
    
    # Read actual sales from historical data
    actuals_df = spark.read.parquet("s3a://retail-lake/year=*/month=*/day=*/*.parquet") \
        .withColumn("event_date", to_date(col("event_time"))) \
        .withColumn("event_hour", hour(col("event_time"))) \
        .groupBy("product_id", "store_id", "event_date", "event_hour") \
        .agg(sum("quantity").alias("actual_demand"))
    
    # Join
    accuracy_df = predictions_df.join(
        actuals_df,
        (predictions_df.product_id == actuals_df.product_id) &
        (predictions_df.store_id == actuals_df.store_id) &
        (predictions_df.forecast_date == actuals_df.event_date) &
        (predictions_df.forecast_hour == actuals_df.event_hour),
        "left"
    ).select(
        predictions_df.product_id,
        predictions_df.store_id,
        predictions_df.forecast_date,
        predictions_df.forecast_hour,
        predictions_df.predicted_demand,
        coalesce(actuals_df.actual_demand, lit(0)).alias("actual_demand"),
        predictions_df.model_version,
        predictions_df.prediction_time
    )
    
    accuracy_df = accuracy_df.withColumn("absolute_error", abs(col("predicted_demand") - col("actual_demand"))) \
        .withColumn("percentage_error", when(col("actual_demand") > 0, col("absolute_error") / col("actual_demand")).otherwise(None))
        
    # Write to ClickHouse via JDBC
    # Note: Using JDBC requires the driver. Alternatively, write to CSV and use clickhouse-client.
    # For simplicity in this environment, we'll use the CSV + clickhouse-client approach as seen in other scripts.
    
    output_path = f"s3a://retail-lake/analytics/accuracy/{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    accuracy_df.write.mode("overwrite").option("header", "true").csv(output_path)
    print(f"Accuracy data saved to {output_path}")
    return output_path

def calculate_restock(spark):
    print("Calculating Restock Recommendations...")
    
    # Read predictions
    predictions_df = spark.read.parquet("s3a://retail-lake/predictions/*")
    
    # Calculate 7-day predicted demand
    predicted_7d = predictions_df \
        .filter(col("forecast_date").between(current_date(), date_add(current_date(), 7))) \
        .groupBy("product_id", "store_id") \
        .agg(sum("predicted_demand").alias("predicted_demand_7d"))
        
    # Calculate historical average (simple proxy)
    historical_df = spark.read.parquet("s3a://retail-lake/year=*/month=*/day=*/*.parquet")
    historical_avg = historical_df \
        .groupBy("product_id", "store_id") \
        .agg((sum("quantity") / 30).alias("historical_avg_7d")) # Rough estimate
        
    restock_df = predicted_7d.join(historical_avg, ["product_id", "store_id"], "left") \
        .withColumn("forecast_date", current_date()) \
        .withColumn("demand_ratio", col("predicted_demand_7d") / col("historical_avg_7d")) \
        .withColumn("recommendation", 
                    when(col("demand_ratio") > 1.5, "URGENT_RESTOCK")
                    .when(col("demand_ratio") > 1.2, "RESTOCK")
                    .otherwise("OK"))
                    
    output_path = f"s3a://retail-lake/analytics/restock/{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    restock_df.write.mode("overwrite").option("header", "true").csv(output_path)
    print(f"Restock data saved to {output_path}")
    return output_path

def main():
    spark = create_spark_session()
    try:
        acc_path = calculate_accuracy(spark)
        restock_path = calculate_restock(spark)
        print("Analytics calculation complete.")
    finally:
        spark.stop()

if __name__ == "__main__":
    main()
