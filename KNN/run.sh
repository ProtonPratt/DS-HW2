#!/bin/bash

# ==============================================================================
# Master Script for running the From-Scratch K-NN MapReduce Job
# This script uses PRE-EXISTING data files.
# ==============================================================================

# --- Configuration ---
OUTPUT_DIR="knn_output"

# --- Script Logic ---

# Check for the correct number of arguments
if [ "$#" -ne 3 ]; then
    echo "Error: Invalid number of arguments."
    echo "Usage: ./run.sh <points_csv_path> <queries_csv_path> <K>"
    exit 1
fi

# Check for the correct Python command
PYTHON_CMD=python3
if ! command -v $PYTHON_CMD &> /dev/null
then
    PYTHON_CMD=python
    if ! command -v $PYTHON_CMD &> /dev/null
    then
        echo "Error: Python not found. Please install Python 3."
        exit 1
    fi
fi

# Assign arguments to variables
POINTS_FILE=$1
QUERIES_FILE=$2
K=$3

echo "================================================="
echo " Starting K-NN MapReduce Job (From Scratch) "
echo "================================================="
echo "Parameters:"
echo "  Points Dataset:        $POINTS_FILE"
echo "  Queries Dataset:       $QUERIES_FILE"
echo "  K (Nearest Neighbors): $K"
echo "-------------------------------------------------"

# 1. Validate that input files exist
echo "[STEP 1/3] Validating input files..."
if [ ! -f "$POINTS_FILE" ]; then
    echo "Error: Points file not found at '$POINTS_FILE'"
    exit 1
fi
if [ ! -f "$QUERIES_FILE" ]; then
    echo "Error: Queries file not found at '$QUERIES_FILE'"
    exit 1
fi
echo "Input files found."
echo "-------------------------------------------------"

# 2. Cleanup old results
echo "[STEP 2/3] Cleaning up previous run..."
rm -rf $OUTPUT_DIR
rm -rf mrf_temp # Clean up temp directory from the framework
echo "Cleanup complete."
echo "-------------------------------------------------"

# 3. Run the MapReduce job
echo "[STEP 3/3] Executing the MapReduce job..."
$PYTHON_CMD knn_job.py $POINTS_FILE $QUERIES_FILE $OUTPUT_DIR $K
if [ $? -ne 0 ]; then
    echo "Error: MapReduce job failed. Aborting."
    exit 1
fi
echo "-------------------------------------------------"

# 4. Display results
echo "Job finished successfully."
echo "================================================="
echo "Output is located in the '$OUTPUT_DIR' directory."
echo "Each file 'part-xxxxx' contains results from one reducer."
echo ""
echo "--- Sample Output (first 10 lines from all part-files) ---"
cat ${OUTPUT_DIR}/part-* | head -n 10
echo "-------------------------------------------------"