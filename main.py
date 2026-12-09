
from ingestion.extract_api import extract_data
from transformations.clean_users import clean_users
from ingestion.pipeline_logger import logger
from transformations.clean_products import clean_products


def run_pipeline():

    logger.info("========== RETAIL DATA PIPELINE STARTED ==========")

    pipeline_status = {
    "Users": "NOT_STARTED",
    "Products": "NOT_STARTED"
    }

    # USERS PIPELINE
    try:
        logger.info("Starting users ingestion")

        extract_data("users?limit=100", "users.json", "users")

        logger.info("Users ingestion completed")

        logger.info("Starting users transformation")

        clean_users()

        logger.info("Users transformation completed")
        pipeline_status["Users"] = "SUCCESS"

    except Exception:
        logger.exception("Users pipeline failed")
        pipeline_status["Users"] = "FAILED"

    # PRODUCTS PIPELINE
    try:
        logger.info("Starting products ingestion")

        extract_data("products?limit=100", "products.json", "products")

        logger.info("Products ingestion completed")
        logger.info("Starting products transformation")
        
        clean_products()

        logger.info("Products transformation completed")
        pipeline_status["Products"] = "SUCCESS"

    except Exception:
        logger.exception("Products pipeline failed")
        pipeline_status["Products"] = "FAILED"

    # FINAL STATUS
    successful = list(pipeline_status.values()).count("SUCCESS")
    failed = list(pipeline_status.values()).count("FAILED")

    logger.info("========== PIPELINE SUMMARY ==========")

    for pipeline, status in pipeline_status.items():
        logger.info(f"{pipeline} Pipeline: {status}")

    logger.info(f"Successful Pipelines: {successful}")
    logger.info(f"Failed Pipelines: {failed}")

    logger.info("======================================")


if __name__ == "__main__":
    run_pipeline()
