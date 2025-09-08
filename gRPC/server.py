import grpc
from concurrent import futures
import graph_pb2
import graph_pb2_grpc
import threading
import networkx as nx
from itertools import combinations

# Reader-Writer lock (shared/exclusive)
class RWLock:
    def __init__(self):
        self.lock = threading.Lock()
        self.read_ready = threading.Condition(self.lock)
        self.readers = 0

    def acquire_read(self):
        with self.lock:
            self.readers += 1

    def release_read(self):
        with self.lock:
            self.readers -= 1
            if self.readers == 0:
                self.read_ready.notify_all()

    def acquire_write(self):
        self.lock.acquire()
        while self.readers > 0:
            self.read_ready.wait()

    def release_write(self):
        self.lock.release()


class UnionGraphService(graph_pb2_grpc.UnionGraphServiceServicer):
    def __init__(self):
        self.graph = nx.Graph()
        self.rwlock = RWLock()

    # Merge submitted adjacency list into union graph
    def SubmitGraph(self, request, context):
        self.rwlock.acquire_write()
        try:
            for entry in request.adj:
                u = entry.node
                if u not in self.graph:
                    self.graph.add_node(u)
                for v in entry.neighbors:
                    self.graph.add_edge(u, v)

            n = self.graph.number_of_nodes()
            e = self.graph.number_of_edges()
            print(f"Graph is combined. The combined graph contains {n} vertices and {e} edges.")

            return graph_pb2.SubmitGraphResponse(
                ok=True,
                node_count=n,
                edge_count=e
            )
        finally:
            self.rwlock.release_write()

    # Independent Set decision (brute force)
    def HasIndependentSet(self, request, context):
        k = request.k
        self.rwlock.acquire_read()
        try:
            nodes = list(self.graph.nodes())
            for subset in combinations(nodes, k):
                if all(not self.graph.has_edge(u, v) for i, u in enumerate(subset) for v in subset[i+1:]):
                    return graph_pb2.HasIndependentSetResponse(
                        result=True,
                        witness_size=k,
                        witness_nodes=list(subset)
                    )
            return graph_pb2.HasIndependentSetResponse(result=False)
        finally:
            self.rwlock.release_read()

    # Matching decision (Blossom algorithm)
    def HasMatching(self, request, context):
        k = request.k
        self.rwlock.acquire_read()
        try:
            matching = nx.algorithms.matching.max_weight_matching(self.graph, maxcardinality=True)
            matching_size = len(matching)
            result = matching_size >= k
            flat = []
            for u, v in matching:
                flat.extend([u, v])

            return graph_pb2.HasMatchingResponse(
                result=result,
                matching_size=matching_size,
                matched_flat=flat
            )
        finally:
            self.rwlock.release_read()


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    graph_pb2_grpc.add_UnionGraphServiceServicer_to_server(UnionGraphService(), server)
    server.add_insecure_port('[::]:50051')
    print("Server started on port 50051...")
    server.start()
    server.wait_for_termination()


if __name__ == '__main__':
    serve()