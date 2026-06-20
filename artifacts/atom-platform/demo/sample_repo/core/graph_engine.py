import networkx as nx
from typing import Dict, List, Any

class ArchitectureGraph:
    def __init__(self):
        self._graph = nx.DiGraph()

    def add_node(self, node_id: str, **attrs) -> None:
        self._graph.add_node(node_id, **attrs)

    def add_edge(self, src: str, dst: str, **attrs) -> None:
        self._graph.add_edge(src, dst, **attrs)

    def pagerank(self) -> Dict[str, float]:
        return nx.pagerank(self._graph)

    def centrality(self) -> Dict[str, float]:
        return nx.betweenness_centrality(self._graph)

    def density(self) -> float:
        return nx.density(self._graph)

    def communities(self) -> List[List[str]]:
        undirected = self._graph.to_undirected()
        return list(nx.community.greedy_modularity_communities(undirected))
