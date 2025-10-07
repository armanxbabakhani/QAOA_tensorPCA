import random
import numpy as np

def generate_kXOR_problem(n, m, k, p, z):
    """
    Generates an m x n binary matrix A and an m x 1 binary vector b
    representing a system of m k-XOR statements about a binary input z.
    
    The system is defined over GF(2).

    Args:
        n (int): The number of binary inputs (length of z).
        m (int): The number of k-XOR statements to generate.
        k (int): The number of variables in each XOR statement.
        p (float): The probability of a statement being mistaken (noisy).
        z (np.ndarray): The input bitstring (a 1D NumPy array of 0s and 1s).

    Returns:
        tuple: A tuple containing:
            - A (np.ndarray): The m x n binary matrix where each row
              represents a statement.
            - b (np.ndarray): The m x 1 binary vector representing the
              expected outcome of each statement.
            - b_true (np.ndarray): The m x 1 binary vector representing the
              true outcome of each statement (before noise is added).
    """
    if not (0 <= p <= 1):
        raise ValueError("Probability p must be between 0 and 1.")
    if not (0 < k <= n):
        raise ValueError("k must be a positive integer less than or equal to n.")
    if not isinstance(z, np.ndarray) or z.shape != (n,) or not np.all(np.isin(z, [0, 1])):
        raise ValueError("Input string z must be a NumPy array of length n with 0s and 1s.")

    # Initialize the binary matrix A and the outcome vector b
    A = np.zeros((m, n), dtype=int)
    b = np.zeros(m, dtype=int)
    
    # Generate m statements (rows of A)
    for i in range(m):
        # Randomly select k unique indices for the XOR statement
        indices = random.sample(range(n), k)
        
        # Set the corresponding entries in the i-th row of A to 1
        A[i, indices] = 1
        
        # Calculate the true outcome of the XOR sum for the input z
        true_outcome = (A[i] @ z) % 2
        
        # Introduce noise with probability p
        if random.random() < p:
            b[i] = 1 - true_outcome
        else:
            b[i] = true_outcome
            
    # Calculate b_true after all rows have been generated
    b_true = (A @ z) % 2
            
    return A, b, b_true


def find_nullspace_gf2(A_matrix):
    """
    Finds a basis for the nullspace of a binary matrix A_matrix over GF(2).

    The function uses Gaussian elimination to transform the matrix into its
    Reduced Row Echelon Form (RREF) and then extracts the basis vectors.

    Args:
        A_matrix (np.ndarray): The binary input matrix (m x n).

    Returns:
        list of np.ndarray: A list of vectors that form a basis for the nullspace.
    """
    m, n = A_matrix.shape
    # Create a mutable copy of the matrix
    A = A_matrix.copy()

    # Apply Gaussian elimination to find the RREF
    pivot_row = 0
    pivot_cols = []
    for j in range(n):  # Iterate through columns
        if pivot_row < m:
            # Find a pivot (first '1') in the current column
            i = pivot_row
            while i < m and A[i, j] == 0:
                i += 1

            if i < m:
                # Swap the current row with the pivot row
                A[[pivot_row, i]] = A[[i, pivot_row]]
                
                # Use the pivot row to eliminate other '1's in the column
                for i in range(m):
                    if i != pivot_row and A[i, j] == 1:
                        # XOR operation over GF(2)
                        A[i] = A[i] ^ A[pivot_row]
                
                pivot_cols.append(j)
                pivot_row += 1
    
    # Identify free variables and construct nullspace basis vectors
    basis = []
    free_vars = [j for j in range(n) if j not in pivot_cols]
    
    # For each free variable, construct a basis vector
    for free_var in free_vars:
        x = np.zeros(n, dtype=int)
        x[free_var] = 1
        
        for i in range(len(pivot_cols)):
            pivot_col = pivot_cols[i]
            # Use the RREF to find the values of the pivot variables
            if pivot_col > free_var:
                continue
            x[pivot_col] = (A[i, free_var]) % 2
        basis.append(x)

    return basis


