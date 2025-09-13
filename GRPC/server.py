# File: server.py
from concurrent import futures
import threading
import grpc
import networkx as nx

# Import generated classes
import graph_service_pb2
import graph_service_pb2_grpc
from google.protobuf import empty_pb2

class GraphQueryServicer(graph_service_pb2_grpc.GraphQueryServiceServicer):
    """Provides methods that implement functionality of the graph query server."""

    def __init__(self):
        # The graph that holds the union of all submitted graphs.
        self.graph = nx.Graph()
        # A lock to ensure thread-safe access to the graph.
        self.lock = threading.Lock()
        print("Server initialized with an empty graph.") 

    def SubmitGraph(self, request, context):
        """Adds edges from a client's graph to the server's union graph."""
        with self.lock:
            edges_to_add = [(edge.u, edge.v) for edge in request.edges]
            self.graph.add_edges_from(edges_to_add)
            print(f"Added {len(edges_to_add)} edges. Current graph has {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges.")
        return empty_pb2.Empty()

    def HasIndependentSet(self, request, context):
        """Checks for an independent set of size k."""
        k = request.k
        result = False
        print(f"Query received: HasIndependentSet of size {k}?")
        
        with self.lock:
            # An independent set in G is a clique in the complement of G.
            if self.graph.number_of_nodes() > 0:
                complement_graph = nx.complement(self.graph)
                
                # find_cliques() returns all maximal cliques. We need the size of the largest one.
                # This is the compatible way to find the maximum clique size.
                cliques = list(nx.find_cliques(complement_graph))
                
                if not cliques:
                    # If there are no cliques (e.g., a graph with nodes but no edges), the max size is 1.
                    # Or if the graph is totally empty, it's 0. Let's handle both.
                    max_clique_size = 1 if self.graph.number_of_nodes() > 0 else 0
                else:
                    max_clique_size = max(len(c) for c in cliques)
                
                result = (max_clique_size >= k)
        
        print(f"-> Result: {result}")
        return graph_service_pb2.QueryResponse(result=result)

    def HasMatching(self, request, context):
        """Checks for a matching of size k."""
        k = request.k
        result = False
        print(f"Query received: HasMatching of size {k}?")

        with self.lock:
            # nx.max_weight_matching with maxcardinality=True finds a maximum cardinality matching.
            if self.graph.number_of_nodes() > 0:
                matching = nx.max_weight_matching(self.graph, maxcardinality=True)
                # The size of the matching is the number of edges.
                result = (len(matching) >= k)
        
        print(f"-> Result: {result}")
        return graph_service_pb2.QueryResponse(result=result)

def serve():
    """Starts the gRPC server."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    graph_service_pb2_grpc.add_GraphQueryServiceServicer_to_server(
        GraphQueryServicer(), server
    )
    server.add_insecure_port('[::]:50051')
    server.start()
    print("Graph Query Server started on port 50051.")
    server.wait_for_termination()

if __name__ == '__main__':
    serve()