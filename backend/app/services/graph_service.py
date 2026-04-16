from neo4j import GraphDatabase
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class GraphService:
    def __init__(self):
        self.uri = settings.NEO4J_URI
        self.user = settings.NEO4J_USER
        self.password = settings.NEO4J_PASSWORD
        self.driver = None
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")

    def close(self):
        if self.driver:
            self.driver.close()

    def create_syllabus_node(self, syllabus_id, name, level, kg_id=None):
        """Create a node in the graph for a syllabus topic."""
        with self.driver.session() as session:
            session.execute_write(self._create_node_tx, syllabus_id, name, level, kg_id)

    @staticmethod
    def _create_node_tx(tx, syllabus_id, name, level, kg_id):
        query = (
            "MERGE (n:Topic {id: $id}) "
            "SET n.name = $name, n.level = $level, n.kg_id = $kg_id "
            "RETURN n"
        )
        tx.run(query, id=syllabus_id, name=name, level=level, kg_id=kg_id)

    def create_relationship(self, parent_id, child_id, rel_type="CONTAINS"):
        """Create a relationship between two topics."""
        with self.driver.session() as session:
            session.execute_write(self._create_rel_tx, parent_id, child_id, rel_type)

    @staticmethod
    def _create_rel_tx(tx, parent_id, child_id, rel_type):
        query = (
            "MATCH (a:Topic {id: $parent_id}), (b:Topic {id: $child_id}) "
            f"MERGE (a)-[r:{rel_type}]->(b) "
            "RETURN r"
        )
        tx.run(query, parent_id=parent_id, child_id=child_id)

    def get_related_topics(self, topic_name: str):
        """Find neighboring topics in the knowledge graph."""
        if not self.driver:
            return []
            
        with self.driver.session() as session:
            return session.execute_read(self._get_related_tx, topic_name)

    @staticmethod
    def _get_related_tx(tx, name):
        # Search for the topic and its immediate connections
        query = (
            "MATCH (t:Topic) WHERE t.name CONTAINS $name "
            "MATCH (t)-[r]-(related:Topic) "
            "RETURN related.name as name, type(r) as relationship "
            "LIMIT 5"
        )
        result = tx.run(query, name=name)
        return [record.data() for record in result]

graph_service = GraphService()
