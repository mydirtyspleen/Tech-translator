"""GraphML exporter — compatible with Gephi, yEd, and Neo4j."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from xml.dom import minidom

from atom_platform.core.contracts.interfaces import IExporter
from atom_platform.core.shared.models import GraphState


class GraphMLExporter(IExporter):
    @property
    def format_name(self) -> str:
        return "graphml"

    def export(self, state: GraphState, output_path: str) -> str:
        graphml = ET.Element(
            "graphml",
            attrib={
                "xmlns": "http://graphml.graphdrawing.org/graphml",
                "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance",
                "xsi:schemaLocation": (
                    "http://graphml.graphdrawing.org/graphml "
                    "http://graphml.graphdrawing.org/graphml/1.0/graphml.xsd"
                ),
            },
        )

        key_defs = [
            ("label", "node", "string"),
            ("file_path", "node", "string"),
            ("language", "node", "string"),
            ("semantic_role", "node", "string"),
            ("traits", "node", "string"),
            ("line_count", "node", "int"),
            ("importance_score", "node", "double"),
            ("risk_score", "node", "double"),
            ("centrality", "node", "double"),
            ("instability", "node", "double"),
            ("coupling", "node", "double"),
            ("relation", "edge", "string"),
            ("weight", "edge", "double"),
        ]
        for attr_id, for_elem, attr_type in key_defs:
            ET.SubElement(
                graphml, "key",
                attrib={"id": attr_id, "for": for_elem,
                        "attr.name": attr_id, "attr.type": attr_type},
            )

        graph_elem = ET.SubElement(
            graphml, "graph",
            attrib={"id": state.scan_id, "edgedefault": "directed"},
        )

        for node in state.nodes.values():
            node_elem = ET.SubElement(graph_elem, "node", attrib={"id": node.node_id})
            self._data(node_elem, "label", node.label)
            self._data(node_elem, "file_path", node.file_path)
            self._data(node_elem, "language", node.language.value)
            self._data(node_elem, "semantic_role", node.semantic_role.value)
            self._data(node_elem, "traits", ",".join(t.value for t in node.traits))
            self._data(node_elem, "line_count", str(node.line_count))
            self._data(node_elem, "importance_score", str(node.importance_score))
            self._data(node_elem, "risk_score", str(node.risk_score))
            self._data(node_elem, "centrality", str(node.centrality))
            self._data(node_elem, "instability", str(node.instability))
            self._data(node_elem, "coupling", str(node.coupling))

        for i, edge in enumerate(state.edges):
            edge_elem = ET.SubElement(
                graph_elem, "edge",
                attrib={"id": f"e{i}", "source": edge.source_id, "target": edge.target_id},
            )
            self._data(edge_elem, "relation", edge.relation)
            self._data(edge_elem, "weight", str(edge.weight))

        tree = ET.ElementTree(graphml)
        raw = ET.tostring(graphml, encoding="unicode")
        pretty = minidom.parseString(raw).toprettyxml(indent="  ")

        out_file = Path(output_path) / "graph.graphml"
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(pretty)
        return str(out_file)

    @staticmethod
    def _data(parent: ET.Element, key: str, value: str) -> None:
        d = ET.SubElement(parent, "data", attrib={"key": key})
        d.text = value
