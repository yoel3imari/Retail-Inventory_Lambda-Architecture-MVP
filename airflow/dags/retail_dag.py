from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

# Default arguments
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2023, 10, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# Create DAG
dag = DAG(
    'retail_batch_processing',
    default_args=default_args,
    description='Daily batch processing of retail inventory data',
    schedule_interval='@daily',
    catchup=False,
    tags=['retail', 'batch', 'spark'],
)

# Spark Submit Task: Ingestion
batch_process_task = BashOperator(
    task_id='process_retail_events',
    bash_command="""
    docker exec spark-master /opt/spark/bin/spark-submit \
        --master spark://spark-master:7077 \
        --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.4.1,org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262 \
        --conf spark.hadoop.fs.s3a.endpoint=http://minio:9000 \
        --conf spark.hadoop.fs.s3a.access.key=minioadmin \
        --conf spark.hadoop.fs.s3a.secret.key=minioadmin \
        --conf spark.hadoop.fs.s3a.path.style.access=true \
        --conf spark.hadoop.fs.s3a.impl=org.apache.hadoop.fs.s3a.S3AFileSystem \
        --conf spark.hadoop.fs.s3a.connection.ssl.enabled=false \
        /app/batch_processor.py
    """,
    dag=dag,
)

# Spark Submit Task: Training
train_model_task = BashOperator(
    task_id='train_model',
    bash_command="""
    docker exec spark-master /opt/spark/bin/spark-submit \
        --master spark://spark-master:7077 \
        --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.4.1,org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262 \
        --conf spark.hadoop.fs.s3a.endpoint=http://minio:9000 \
        --conf spark.hadoop.fs.s3a.access.key=minioadmin \
        --conf spark.hadoop.fs.s3a.secret.key=minioadmin \
        --conf spark.hadoop.fs.s3a.path.style.access=true \
        --conf spark.hadoop.fs.s3a.impl=org.apache.hadoop.fs.s3a.S3AFileSystem \
        --conf spark.hadoop.fs.s3a.connection.ssl.enabled=false \
        /app/ml_demand_forecast.py
    """,
    dag=dag,
)

# Spark Submit Task: Prediction
generate_predictions_task = BashOperator(
    task_id='generate_predictions',
    bash_command="""
    docker exec spark-master /opt/spark/bin/spark-submit \
        --master spark://spark-master:7077 \
        --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.4.1,org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262 \
        --conf spark.hadoop.fs.s3a.endpoint=http://minio:9000 \
        --conf spark.hadoop.fs.s3a.access.key=minioadmin \
        --conf spark.hadoop.fs.s3a.secret.key=minioadmin \
        --conf spark.hadoop.fs.s3a.path.style.access=true \
        --conf spark.hadoop.fs.s3a.impl=org.apache.hadoop.fs.s3a.S3AFileSystem \
        --conf spark.hadoop.fs.s3a.connection.ssl.enabled=false \
        /app/ml_prediction_batch.py
    """,
    dag=dag,
)

# Spark Submit Task: Analytics
calculate_analytics_task = BashOperator(
    task_id='calculate_analytics',
    bash_command="""
    docker exec spark-master /opt/spark/bin/spark-submit \
        --master spark://spark-master:7077 \
        --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.4.1,org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262 \
        --conf spark.hadoop.fs.s3a.endpoint=http://minio:9000 \
        --conf spark.hadoop.fs.s3a.access.key=minioadmin \
        --conf spark.hadoop.fs.s3a.secret.key=minioadmin \
        --conf spark.hadoop.fs.s3a.path.style.access=true \
        --conf spark.hadoop.fs.s3a.impl=org.apache.hadoop.fs.s3a.S3AFileSystem \
        --conf spark.hadoop.fs.s3a.connection.ssl.enabled=false \
        /app/batch_analytics.py
    """,
    dag=dag,
)

# ClickHouse Load Task: Accuracy
load_accuracy_task = BashOperator(
    task_id='load_accuracy',
    bash_command="""
    docker exec clickhouse clickhouse-client --query "INSERT INTO retail.prediction_accuracy SELECT * FROM S3('http://minio:9000/retail-lake/analytics/accuracy/*/*.csv', 'minioadmin', 'minioadmin', 'CSVWithNames')"
    """,
    dag=dag,
)

# ClickHouse Load Task: Restock
load_restock_task = BashOperator(
    task_id='load_restock',
    bash_command="""
    docker exec clickhouse clickhouse-client --query "INSERT INTO retail.restock_recommendations SELECT * FROM S3('http://minio:9000/retail-lake/analytics/restock/*/*.csv', 'minioadmin', 'minioadmin', 'CSVWithNames')"
    """,
    dag=dag,
)

# Dependencies
batch_process_task >> train_model_task >> generate_predictions_task >> calculate_analytics_task
calculate_analytics_task >> load_accuracy_task
calculate_analytics_task >> load_restock_task
