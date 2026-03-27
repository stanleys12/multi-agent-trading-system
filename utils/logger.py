import logging
import sys

def get_logger(name: str) -> logging.Logger:
    """
    Returns a configured logger for the trading system.
    """
    logger = logging.getLogger(name)
    
    # Only configure if it doesn't already have handlers to prevent double logging
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        # Create console handler with formatting
        ch = logging.StreamHandler(sys.stdout)
        ch.setLevel(logging.INFO)
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        ch.setFormatter(formatter)
        
        # Add handler to logger
        logger.addHandler(ch)
        
        # Prevent propagation to the root logger
        logger.propagate = False
        
    return logger
