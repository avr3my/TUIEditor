import logging

def setup_logger() -> logging.Logger:
    logger = logging.getLogger("myapp")
    logger.setLevel(logging.DEBUG)

    # File output
    file_handler = logging.FileHandler("out.log")
    file_handler.setLevel(logging.INFO)

    # Format
    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(formatter)

    # Attach if not already added
    if not logger.handlers:
        logger.addHandler(file_handler)

    return logger


# Example usage
logger = setup_logger()
logger.info("Logger initialized.")
