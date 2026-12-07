#!/usr/bin/env bash
set -euo pipefail

build_directory=/opt/spark/output/.kafka-to-bronze-build
classes_directory="${build_directory}/classes"
application_jar="${build_directory}/kafka-to-bronze.jar"
source_file=/opt/spark/app/kafka-to-bronze.scala
connector_coordinates=org.apache.spark:spark-sql-kafka-0-10_2.13:4.3.0
# Executors share the ivy directory (same bind mount) with the driver, which resolves the packages on startup
ivy_directory=/opt/spark/output/.ivy2.5.2
kafka_connector_jars="${ivy_directory}/jars/org.apache.spark_spark-sql-kafka-0-10_2.13-4.3.0.jar:${ivy_directory}/jars/org.apache.spark_spark-token-provider-kafka-0-10_2.13-4.3.0.jar:${ivy_directory}/jars/org.apache.kafka_kafka-clients-3.9.2.jar:${ivy_directory}/jars/org.apache.commons_commons-pool2-2.13.1.jar"
# No clue why these dependencies are not automatically passed from driver to executor though
# TODO: bake these jars into a special image when moving from bind mount to MinIO

rm -rf "${build_directory}"
mkdir -p "${classes_directory}"

java \
  -cp "/opt/spark/jars/*" \
  scala.tools.nsc.Main \
  -classpath "/opt/spark/jars/*" \
  -d "${classes_directory}" \
  "${source_file}"

jar --create \
  --file "${application_jar}" \
  -C "${classes_directory}" .

exec /opt/spark/bin/spark-submit \
  --class KafkaToBronzeParquet \
  --master spark://spark-master:7077 \
  --deploy-mode cluster \
  --supervise \
  --conf "spark.executor.extraClassPath=${kafka_connector_jars}" \
  --conf "spark.jars.ivy=${ivy_directory}" \
  --repositories https://maven-central.storage-download.googleapis.com/maven2 \
  --packages "${connector_coordinates}" \
  "${application_jar}"
