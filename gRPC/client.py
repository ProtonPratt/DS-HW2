import grpc
import graph_pb2
import graph_pb2_grpc


def read_adjacency_list():
    print("Enter adjacency list (node neigh1 neigh2 ...).")
    print("Press Enter on blank line to finish.")

    adj_dict = {}
    while True:
        line = input().strip()
        if not line:
            break
        parts = line.split()
        try:
            node = int(parts[0])
            neighbors = [int(x) for x in parts[1:]]
        except ValueError:
            print("Invalid input, must be integers.")
            return None
        if node in adj_dict:
            print(f"Duplicate entry for node {node}")
            return None
        adj_dict[node] = neighbors

    # Check undirected condition
    for u, nbrs in adj_dict.items():
        for v in nbrs:
            if v not in adj_dict or u not in adj_dict[v]:
                print(f"Invalid adjacency: {u} -> {v} but not {v} -> {u}")
                return None

    return adj_dict


def build_submit_request(client_id, adj_dict):
    entries = []
    for node, nbrs in adj_dict.items():
        entries.append(
            graph_pb2.AdjacencyEntry(
                node=node,
                neighbors=nbrs
            )
        )
    return graph_pb2.SubmitGraphRequest(client_id=client_id, adj=entries)


def submit_graph(stub, client_id):
    adj_dict = read_adjacency_list()
    if not adj_dict:
        print("Graph submission failed due to invalid adjacency list.")
        return
    req = build_submit_request(client_id, adj_dict)
    resp = stub.SubmitGraph(req)
    if resp.ok:
        print("Graph was successfully submitted.")
    else:
        print("Graph submission failed.")


def has_independent_set(stub):
    k = int(input("Enter k: "))
    req = graph_pb2.HasKRequest(k=k)
    resp = stub.HasIndependentSet(req)
    print("Result:", resp.result)
    if resp.result:
        print("Witness size:", resp.witness_size)
        print("Witness nodes:", list(resp.witness_nodes))


def has_matching(stub):
    k = int(input("Enter k: "))
    req = graph_pb2.HasKRequest(k=k)
    resp = stub.HasMatching(req)
    print("Result:", resp.result)
    print("Matching size:", resp.matching_size)
    if resp.result:
        pairs = []
        flat = list(resp.matched_flat)
        for i in range(0, len(flat), 2):
            pairs.append((flat[i], flat[i+1]))
        print("Matching pairs:", pairs)


def main():
    channel = grpc.insecure_channel("localhost:50051")
    stub = graph_pb2_grpc.UnionGraphServiceStub(channel)

    # Ask for client ID once at startup
    client_id = input("Enter Client ID: ")

    while True:
        print("\n===== MENU =====")
        print("1. Submit Graph")
        print("2. Has Independent Set")
        print("3. Has Matching")
        print("4. Exit")
        choice = input("Enter choice: ")

        if choice == "1":
            submit_graph(stub, client_id)
        elif choice == "2":
            has_independent_set(stub)
        elif choice == "3":
            has_matching(stub)
        elif choice == "4":
            break
        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()