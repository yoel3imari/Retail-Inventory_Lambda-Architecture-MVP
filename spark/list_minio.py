from pyspark.sql import SparkSession

def main():
    spark = SparkSession.builder \
        .appName("ListMinIO") \
        .config("spark.jars.packages", 
                "org.apache.spark:spark-sql-kafka-0-10_2.12:3.4.1,"
                "org.apache.hadoop:hadoop-aws:3.3.4,"
                "com.amazonaws:aws-java-sdk-bundle:1.12.262") \
        .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000") \
        .config("spark.hadoop.fs.s3a.access.key", "minioadmin") \
        .config("spark.hadoop.fs.s3a.secret.key", "minioadmin") \
        .config("spark.hadoop.fs.s3a.path.style.access", "true") \
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
        .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")
    
    print("Listing s3a://retail-lake/...")
    try:
        # Try to read everything and show partitions
        df = spark.read.parquet("s3a://retail-lake/")
        df.show()
        print("Partitions:")
        df.printSchema()
        
        # Also try to list using Hadoop FS API if possible, but Spark read is easier
        # If read fails, it means empty or wrong format
        
    except Exception as e:
        print(f"Error reading path: {e}")

if __name__ == "__main__":
    main()
