#!/usr/bin/env bash
set -euo pipefail

build_directory=/opt/spark/output/.kafka-to-bronze-build
classes_directory="${build_directory}/classes"
application_jar="${build_directory}/kafka-to-bronze.jar"
ivy_directory=/opt/spark/output/.ivy2.5.2
source_file=/opt/spark/app/kafka-to-bronze.scala
connector_coordinates=org.apache.spark:spark-sql-kafka-0-10_2.13:4.3.0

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
  --conf "spark.jars.ivy=${ivy_directory}" \
  --packages "${connector_coordinates}" \
  "${application_jar}"
