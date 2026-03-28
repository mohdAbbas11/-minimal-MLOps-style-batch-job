import argparse
import logging
import time
import json
import sys
import os
import yaml
import pandas as pd
import numpy as np

def setup_logger(log_file):
    logger = logging.getLogger('MLOpsBatchJob')
    logger.setLevel(logging.INFO)
    
    # Create handlers
    file_handler = logging.FileHandler(log_file)
    console_handler = logging.StreamHandler(sys.stdout)
    
    # Create formatters and add it to handlers
    log_format = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(log_format)
    console_handler.setFormatter(log_format)
    
    # Add handlers to the logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

def write_error_metrics(output_file, version, error_message):
    metrics = {
        "version": version,
        "status": "error",
        "error_message": error_message
    }
    with open(output_file, 'w') as f:
        json.dump(metrics, f, indent=4)
    print(json.dumps(metrics, indent=4))

def main():
    start_time = time.time()
    
    parser = argparse.ArgumentParser(description="MLOps Batch Job Task 0")
    parser.add_argument('--input', required=True, help='Path to input dataset (data.csv)')
    parser.add_argument('--config', required=True, help='Path to config file (config.yaml)')
    parser.add_argument('--output', required=True, help='Path to output metrics (metrics.json)')
    parser.add_argument('--log-file', required=True, help='Path to log file (run.log)')
    
    args = parser.parse_args()
    
    version = "unknown" # Default if config fails early
    
    try:
        # Setup logging
        logger = setup_logger(args.log_file)
        logger.info(f"Job started. Log file: {args.log_file}")
        
        # 1) Load + validate config
        logger.info(f"Loading config from {args.config}")
        if not os.path.exists(args.config):
            raise FileNotFoundError(f"Config file not found: {args.config}")
            
        with open(args.config, 'r') as f:
            try:
                config = yaml.safe_load(f)
            except yaml.YAMLError as e:
                raise ValueError(f"Invalid config structure (YAML error): {e}")
                
        if not isinstance(config, dict):
            raise ValueError("Invalid config structure: Expected a dictionary.")
            
        required_config_keys = ['seed', 'window', 'version']
        missing_keys = [k for k in required_config_keys if k not in config]
        if missing_keys:
            raise ValueError(f"Config is missing required fields: {', '.join(missing_keys)}")
            
        seed = config['seed']
        window = config['window']
        version = config['version']
        
        if not isinstance(window, int) or window <= 0:
            raise ValueError("Config 'window' must be a positive integer.")
            
        logger.info(f"Config loaded + validated (seed={seed}, window={window}, version='{version}')")
        
        # Set seed
        np.random.seed(seed)
        
        # 2) Load + validate dataset
        logger.info(f"Loading dataset from {args.input}")
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Missing input file: {args.input}")
            
        if os.path.getsize(args.input) == 0:
            raise ValueError("Empty file.")
            
        try:
            df = pd.read_csv(args.input)
        except Exception as e:
            raise ValueError(f"Invalid CSV format: {e}")
            
        if df.empty:
            raise ValueError("Empty file (No data rows found).")
            
        if 'close' not in df.columns:
            raise ValueError("Missing required column 'close' in dataset.")
            
        rows_processed = len(df)
        logger.info(f"Rows loaded: {rows_processed}")
        
        # 3) Processing steps (rolling mean, signal generation)
        logger.info("Computing rolling mean...")
        # Fill NaN values in rolling mean with a dummy high value to ensure consistent 0 signal for the first window-1 elements, 
        # or we can let Pandas handle it (NaN < close is False).
        rolling_mean = df['close'].rolling(window=window).mean()
        
        logger.info("Generating binary signal...")
        # Since NaNs evaluate to False in `> ` operations, the first `window-1` elements will correctly default to 0.
        signal = (df['close'] > rolling_mean).astype(int)
        
        signal_rate = float(signal.mean())
        latency_ms = int((time.time() - start_time) * 1000)
        
        # 5) Metrics summary
        logger.info(f"Metrics summary: rows_processed={rows_processed}, signal_rate={signal_rate:.4f}, latency_ms={latency_ms}")
        
        metrics = {
            "version": version,
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": round(signal_rate, 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }
        
        # Write metrics JSON
        with open(args.output, 'w') as f:
            json.dump(metrics, f, indent=4)
            
        # Print final metrics JSON to stdout
        print(json.dumps(metrics, indent=4))
        
        logger.info("Job ended successfully.")
        
    except Exception as e:
        error_msg = str(e)
        if 'logger' in locals():
            logger.error(f"Job failed with exception: {error_msg}")
        else:
            print(f"Startup error: {error_msg}")
            
        write_error_metrics(args.output, version, error_msg)
        if 'logger' in locals():
            logger.info("Job ended with status: error")
        sys.exit(1)

if __name__ == "__main__":
    main()
