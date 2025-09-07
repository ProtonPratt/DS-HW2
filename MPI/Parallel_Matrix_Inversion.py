from mpi4py import MPI
import numpy as np

def PMI():
    comm = MPI.COMM_WORLD
    size = comm.Get_size()
    rank = comm.Get_rank()

    if rank == 0:
        n = int(input().strip())
        M = []
        for i in range(n):
            row_data = input().strip().split()
            row = [float(x) for x in row_data]
            # Agument identity matrix
            for j in range(n, 2*n):
                if i == j - n:
                    row.append(1.0)
                else:
                    row.append(0.0)
            M.append(row)
        M = np.array(M, dtype=float)
    else:
        M = None
        n = None

    n = comm.bcast(n, root=0)

    # Row distribution
    no_of_proc_rows = n // size
    no_of_extra_rows = n % size

    sendcounts = []
    displs = []
    current_displ = 0
    
    for i in range(size):
        if i < no_of_extra_rows:
            rows_this_proc = no_of_proc_rows + 1
        else:
            rows_this_proc = no_of_proc_rows
        sendcounts.append(rows_this_proc)
        displs.append(current_displ)
        current_displ += rows_this_proc

    if rank < no_of_extra_rows:
        loc_rows = no_of_proc_rows + 1
    else:
        loc_rows = no_of_proc_rows

    local_M = np.zeros((loc_rows, 2*n), dtype=float)

    # Matrix Distribution   
    sendcounts_elements = [count * (2*n) for count in sendcounts]
    displs_elements = [disp * (2*n) for disp in displs]
    
    comm.Scatterv([M, sendcounts_elements, displs_elements, MPI.DOUBLE], local_M, root=0)

    if rank == 0:
        pivot_ind_proc = [0] * size

    # Gaussian Elimination
    for k in range(n):
        # Find local maximum in column k (only in rows >= k)
        loc_max_val = 0.0
        loc_max_ind = -1
        
        for local_row in range(loc_rows):
            global_row = displs[rank] + local_row
            if global_row >= k: 
                val = abs(local_M[local_row, k])
                if val > loc_max_val:
                    loc_max_val = val
                    loc_max_ind = global_row
        
        # Find global maximum across all processes
        loc_max_pair = (loc_max_val, loc_max_ind)
        global_max_pair = comm.allreduce(loc_max_pair, op=MPI.MAXLOC)
        global_max_val, global_max_ind = global_max_pair

        # Check for singularity
        if global_max_ind != -1 and global_max_val <= 1e-12:
            if rank == 0:
                print("The Matrix is Singular")
            comm.Abort(1)
        
        # Row swapping if needed
        if global_max_ind != k:
            pivot_row_proc = -1
            max_row_proc = -1
            
            for p in range(size):
                if k >= displs[p] and k < displs[p] + sendcounts[p]:
                    pivot_row_proc = p
                if global_max_ind >= displs[p] and global_max_ind < displs[p] + sendcounts[p]:
                    max_row_proc = p
            
            buff1 = np.zeros(2*n, dtype=float)
            buff2 = np.zeros(2*n, dtype=float)
            
            if rank == pivot_row_proc:
                local_idx = k - displs[rank]
                buff1[:] = local_M[local_idx, :]
            
            if rank == max_row_proc:
                local_idx = global_max_ind - displs[rank]
                buff2[:] = local_M[local_idx, :]
            
            comm.Bcast(buff1, root=pivot_row_proc)
            comm.Bcast(buff2, root=max_row_proc)

            if rank == pivot_row_proc:
                local_idx = k - displs[rank]
                local_M[local_idx, :] = buff2
            
            if rank == max_row_proc:
                local_idx = global_max_ind - displs[rank]
                local_M[local_idx, :] = buff1
        
        pivot_row_proc = -1
        for p in range(size):
            if k >= displs[p] and k < displs[p] + sendcounts[p]:
                pivot_row_proc = p
        
        # Normalize the pivot row
        pivot_row = np.zeros(2*n, dtype=float)
        if rank == pivot_row_proc:
            local_idx = k - displs[rank]
            pivot_val = local_M[local_idx, k]
            local_M[local_idx, :] /= pivot_val
            pivot_row[:] = local_M[local_idx, :]
        
        # Broadcast the normalized pivot row to all processes
        comm.Bcast(pivot_row, root=pivot_row_proc)
        
        # Eliminate column k from all other rows
        for local_row in range(loc_rows):
            global_row = displs[rank] + local_row
            if global_row != k:
                factor = local_M[local_row, k]
                local_M[local_row, :] -= factor * pivot_row

    # Gather all the processed rows back to root
    recvcounts_elements = [count * (2*n) for count in sendcounts]
    displs_elements = [disp * (2*n) for disp in displs]
    
    comm.Gatherv(local_M, [M, recvcounts_elements, displs_elements, MPI.DOUBLE], root=0)

    # Display the inverse matrix with precision of 2 decimal places
    if rank == 0:
        for row in range(n):
            for col in range(n, 2*n):
                print(f"{M[row, col]:.2f}", end=" ")
            print() 

def main():
    PMI()

if __name__ == "__main__":
    main()