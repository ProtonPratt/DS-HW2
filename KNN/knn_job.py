# knn_job.py

import sys
import math
from map_reduce_framework import MapReduce

# Global variable to hold the full dataset, simulating a distributed cache
K = 10
ALL_POINTS = []

def load_all_points(filename):
    """Loads the entire reference dataset (points.csv) into the global ALL_POINTS list."""
    global ALL_POINTS
    with open(filename, 'r') as f:
        for line in f:
            # Skip empty lines
            if not line.strip():
                continue
            parts = [float(p) for p in line.strip().split(',')]
            ALL_POINTS.append(parts)

def euclidean_distance(p1, p2):
    """Calculates the Euclidean distance between two points."""
    return math.sqrt(sum([(a - b) ** 2 for a, b in zip(p1, p2)]))

def map_function(filename, lines):
    """
    K-NN Map Function: For each query point, calculates the distance to ALL reference points.
    """
    mapped_data = []
    for line in lines:
        # Skip empty lines
        if not line.strip():
            continue
        query_point = [float(p) for p in line.strip().split(',')]
        query_point_key = tuple(query_point) # Use tuple as a hashable key

        for point in ALL_POINTS:
            dist = euclidean_distance(query_point, point)
            # Emit: (query_point, (distance, neighbor_point))
            mapped_data.append((query_point_key, (dist, point)))
    return mapped_data

def reduce_function(key, values):
    """
    K-NN Reduce Function: Finds the K closest neighbors from all the values for a given key.
    """
    # Sort the neighbors by distance (the first element of the value tuple)
    values.sort(key=lambda x: x[0])
    
    # Get the top K neighbors
    top_k_neighbors = [neighbor for dist, neighbor in values[:K]]
    
    # Format for clean output
    key_str = ','.join(map(str, key))
    neighbors_str = '; '.join([','.join(map(str, p)) for p in top_k_neighbors])
    
    # Yield a single result for this key
    yield key_str, neighbors_str

if __name__ == "__main__":
    if len(sys.argv) != 5:
        print("Usage: python knn_job.py <points_file> <queries_file> <output_dir> <K>")
        sys.exit(1)

    points_file = sys.argv[1]
    queries_file = sys.argv[2]
    output_dir = sys.argv[3]
    K = int(sys.argv[4])

    # Load the entire reference dataset into the global variable for mappers to use
    print(f"Loading reference dataset from {points_file} into memory...")
    load_all_points(points_file)
    print(f"Dataset with {len(ALL_POINTS)} points loaded.")

    # Instantiate and run the MapReduce job.
    # The mappers will process the queries_file.
    mr_job = MapReduce(map_function, reduce_function)
    mr_job.run([queries_file], output_dir)