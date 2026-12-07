import org.apache.spark.sql.SparkSession
import org.apache.spark.sql.functions.current_timestamp
import org.apache.spark.sql.streaming.Trigger

object KafkaToBronzeParquet {
  def main(args: Array[String]): Unit = {
    val spark = SparkSession.builder
      .appName("KafkaToBronzeParquet")
      .getOrCreate()

    spark.sparkContext.setLogLevel("WARN")

    val bronzeStream = spark.readStream
      .format("kafka")
      .option("kafka.bootstrap.servers", "kafka:29092")
      .option("subscribePattern", "socnet\\..*")
      .option("startingOffsets", "earliest")
      .load()
      .selectExpr(
        "topic",
        "partition",
        "offset",
        "timestamp AS kafka_timestamp",
        "CAST(key AS STRING) AS key",
        "CAST(value AS STRING) AS value"
      )
      .withColumn("ingestion_timestamp", current_timestamp())

    val query = bronzeStream.writeStream
      .format("parquet")
      .option("path", "/opt/spark/output/parquet/bronze")
      .option(
        "checkpointLocation",
        "/opt/spark/output/checkpoints/bronze_to_parquet"
      )
      .outputMode("append")
      .partitionBy("topic")
      .trigger(Trigger.ProcessingTime("5 seconds"))
      .start()

    query.awaitTermination()
  }
}
