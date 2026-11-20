from pyspark.sql import SparkSession, functions as F

SILVER_TABLE = "lakehouse.silver.products"
GOLD_TABLE = "lakehouse.gold.product_category_summary"

spark = (
    SparkSession.builder
    .appName("ucv-validate")
    .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
    .config("spark.sql.catalog.lakehouse", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.lakehouse.type", "hadoop")
    .config("spark.sql.catalog.lakehouse.warehouse", "s3a://ucv-data-platform/products")
    .config("spark.hadoop.fs.s3a.endpoint", "http://floci:4566")
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
    .config("spark.hadoop.fs.s3a.access.key", "test")
    .config("spark.hadoop.fs.s3a.secret.key", "test")
    .config("spark.hadoop.fs.s3a.aws.credentials.provider",
            "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider")
    .getOrCreate()
)

silver = spark.table(SILVER_TABLE)
gold = spark.table(GOLD_TABLE)

print("VALIDACION 4 - Silver product_id nulos:", silver.filter(F.col("product_id").isNull()).count())
print("VALIDACION 4 - Silver price <= 0:", silver.filter(F.col("price") <= 0).count())
print("VALIDACION 5 - Silver product_id duplicados:",
      silver.groupBy("product_id").count().filter("count > 1").count())
print("VALIDACION 6 - Gold filas:", gold.count(),
      "| categorias distintas:", gold.select("category").distinct().count())
print("VALIDACION 7 - Gold product_count <= 0:", gold.filter(F.col("product_count") <= 0).count())
print("VALIDACION 7 - Suma product_count Gold:", gold.agg(F.sum("product_count")).collect()[0][0],
      "| filas Silver:", silver.count())

spark.stop()