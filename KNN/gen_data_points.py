import csv
import random
import argparse

def generate_csv_data(filename, num_points, num_dimensions, min_val=0.0, max_val=1000.0):
    """
    Generates a CSV file with random floating-point data.

    Args:
        filename (str): The name of the output CSV file.
        num_points (int): The number of data points (rows) to generate.
        num_dimensions (int): The number of dimensions (columns) for each point.
        min_val (float): The minimum value for the random coordinates.
        max_val (float): The maximum value for the random coordinates.
    """
    try:
        with open(filename, 'w', newline='') as csvfile:
            csv_writer = csv.writer(csvfile)
            for _ in range(num_points):
                # Generate a list of random floating-point numbers for one point
                point = [random.uniform(min_val, max_val) for _ in range(num_dimensions)]
                csv_writer.writerow(point)
        print(f"Successfully generated {num_points} points in '{filename}'.")
    except IOError as e:
        print(f"Error writing to file {filename}: {e}")

def main():
    """
    Main function to parse command-line arguments and generate data.
    """
    parser = argparse.ArgumentParser(description="Generate CSV files with random N-dimensional points.")
    parser.add_argument("filename", type=str, help="The name of the output CSV file (e.g., points.csv).")
    parser.add_argument("num_points", type=int, help="The number of data points to generate.")
    parser.add_argument("num_dimensions", type=int, help="The number of dimensions for each point.")
    parser.add_argument("--min", type=float, default=0.0, help="The minimum value for any coordinate.")
    parser.add_argument("--max", type=float, default=1000.0, help="The maximum value for any coordinate.")

    args = parser.parse_args()

    generate_csv_data(args.filename, args.num_points, args.num_dimensions, args.min, args.max)

if __name__ == "__main__":
    main()