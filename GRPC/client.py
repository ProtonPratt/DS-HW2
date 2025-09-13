# File: client.py
import grpc

# Import generated classes
import graph_service_pb2
import graph_service_pb2_grpc

def build_graph_message(adj_list):
    """Helper function to create a Graph message from an adjacency list."""
    edges = []
    for u, neighbors in adj_list.items():
        for v in neighbors:
            # To avoid duplicate edges in an undirected graph
            if u < v:
                edges.append(graph_service_pb2.Edge(u=u, v=v))
    return graph_service_pb2.Graph(edges=edges)

def run():
    """Runs the client."""
    # Connect to the server
    with grpc.insecure_channel('localhost:50051') as channel:
        stub = graph_service_pb2_grpc.GraphQueryServiceStub(channel)
        
        print("--- Client Session Started ---")

        # === First Submission & Query ===
        print("\n1. Submitting first graph: a 4-cycle (0-1-2-3-0)")
        adj_list1 = {0: [1, 3], 1: [0, 2], 2: [1, 3], 3: [0, 2]}
        graph_msg1 = build_graph_message(adj_list1)
        stub.SubmitGraph(graph_msg1)
        print("Graph 1 submitted.")

        # Query for matching of size 2 (should be True)
        response = stub.HasMatching(graph_service_pb2.QueryRequest(k=2))
        print(f"Does the graph have a matching of size 2? -> {response.result}")

        # Query for independent set of size 2 (should be True, e.g., {0, 2})
        response = stub.HasIndependentSet(graph_service_pb2.QueryRequest(k=2))
        print(f"Does the graph have an independent set of size 2? -> {response.result}")
        
        # Query for independent set of size 3 (should be False)
        response = stub.HasIndependentSet(graph_service_pb2.QueryRequest(k=3))
        print(f"Does the graph have an independent set of size 3? -> {response.result}")

        # === Second Submission & Query ===
        print("\n2. Submitting second graph: an edge (4-5) and a triangle (5-6-7-5)")
        adj_list2 = {4: [5], 5: [4, 6, 7], 6: [5, 7], 7: [5, 6]}
        graph_msg2 = build_graph_message(adj_list2)
        stub.SubmitGraph(graph_msg2)
        print("Graph 2 submitted. Server now holds the union.")
        
        # The union graph now has a larger matching. Let's check for size 3.
        # e.g., {(0,1), (2,3), (6,7)} is a matching of size 3.
        response = stub.HasMatching(graph_service_pb2.QueryRequest(k=3))
        print(f"Does the union graph have a matching of size 3? -> {response.result}")
        
        # The union graph has an independent set of size 3.
        # e.g., {0, 2, 4}
        response = stub.HasIndependentSet(graph_service_pb2.QueryRequest(k=3))
        print(f"Does the union graph have an independent set of size 3? -> {response.result}")

        print("\n--- Client Session Ended ---")

if __name__ == '__main__':
    run()