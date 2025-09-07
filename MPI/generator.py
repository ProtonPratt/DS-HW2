import numpy as np

def generate_non_singular_matrix(n):
    while True:
        # Generate a random integer matrix
        mat = np.random.randint(-10, 11, size=(n, n))
        # Check if matrix is non-singular (det != 0)
        if np.linalg.det(mat) != 0:
            return mat

def save_matrix_to_file(matrix, filename="input.txt"):
    with open(filename, "w") as f:
        f.write(str(len(matrix)) + "\n")  # first line = size of matrix
        for row in matrix:
            f.write(" ".join(map(str, row)) + "\n")

if __name__ == "__main__":
    n = int(input("Enter number of rows for the matrix: "))
    matrix = generate_non_singular_matrix(n)
    save_matrix_to_file(matrix)
    print(f"Non-singular {n}x{n} matrix generated and saved in input.txt")