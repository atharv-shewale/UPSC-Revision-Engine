"""
Bootstrap UPSC Syllabus into Neo4j Knowledge Graph.

This script creates the official UPSC Civil Services Examination syllabus structure
as nodes and relationships in Neo4j, enabling structured knowledge retrieval.

Run with: python -m scripts.bootstrap_upsc_syllabus
"""

from neo4j import GraphDatabase
from app.core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Official UPSC GS Syllabus Structure
UPSC_SYLLABUS = {
    "General Studies": {
        "Paper 1": {
            "Modern History": [
                "Modern Indian history from about middle of eighteenth century",
                "Colonialism and British Expansion",
                "Renaissance and Reform Movements",
                "Indian National Movement",
                "Independence and Partition"
            ],
            "World History": [
                "Significant events from world history",
                "Industrial Revolution",
                "World Wars",
                "Cold War",
                "Decolonization"
            ],
            "Geography": [
                "Physical geography",
                "Climatology",
                "Biogeography",
                "Indian geography",
                "World geography",
                "Cartography"
            ],
            "Indian Culture": [
                "Ancient and Medieval India",
                "Literature and Arts",
                "Architecture",
                "Philosophy and Religion",
                "Performing Arts",
                "Society and Development"
            ]
        },
        "Paper 2": {
            "Indian Polity": [
                "The Indian Constitution",
                "Fundamental Rights and Duties",
                "Parliament and State Legislatures",
                "Executive",
                "Judiciary",
                "Election Commission",
                "Union and State Administration"
            ],
            "Indian Economy": [
                "Economic Survey",
                "Monetary and Fiscal Policy",
                "Agriculture",
                "Industry",
                "Infrastructure",
                "Trade and Commerce",
                "Economic Development"
            ],
            "Social Issues": [
                "Education",
                "Health",
                "Poverty and Inequality",
                "Social Security",
                "Welfare Schemes",
                "Demographics"
            ],
            "International Relations": [
                "India's Foreign Policy",
                "Bilateral Relations",
                "International Organizations",
                "Regional Issues"
            ]
        },
        "Paper 3": {
            "Technology": [
                "Information Technology",
                "Artificial Intelligence",
                "Biotechnology",
                "Space Technology",
                "Cybersecurity"
            ],
            "Environment": [
                "Conservation",
                "Pollution Control",
                "Climate Change",
                "Biodiversity",
                "Environmental Laws"
            ],
            "Agriculture": [
                "Crop Production",
                "Animal Husbandry",
                "Fisheries",
                "Forestry",
                "Agricultural Economics"
            ],
            "Disaster Management": [
                "Natural Disasters",
                "Mitigation Strategies",
                "Preparedness",
                "Recovery"
            ]
        },
        "Paper 4": {
            "Ethics": [
                "Ethics and Human Interface",
                "Aptitude",
                "Public Administration",
                "Case Studies"
            ]
        }
    }
}


class UPSCSyllabusBuilder:
    def __init__(self, uri: str, user: str, password: str):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.session = self.driver.session()
    
    def close(self):
        self.session.close()
        self.driver.close()
    
    def clear_existing_syllabus(self):
        """Clear existing Topic nodes (be careful!)."""
        logger.info("Clearing existing syllabus nodes...")
        self.session.run("MATCH (t:Topic) DETACH DELETE t")
        logger.info("✅ Existing nodes cleared")
    
    def create_root_node(self):
        """Create root node for entire syllabus."""
        query = """
        MERGE (root:Topic {id: "root", name: "UPSC Syllabus", level: "root"})
        RETURN root
        """
        self.session.run(query)
        logger.info("✅ Created root node")
    
    def create_nodes_and_relationships(self):
        """Create all nodes and hierarchical relationships."""
        node_count = 0
        rel_count = 0
        
        # Create root first
        self.create_root_node()
        
        for stream, papers in UPSC_SYLLABUS.items():
            # Create stream node
            stream_id = stream.replace(" ", "_").lower()
            stream_query = f"""
            MERGE (stream:Topic {{id: "{stream_id}", name: "{stream}", level: "stream"}})
            MERGE (root:Topic {{id: "root"}})
            MERGE (root)-[:CONTAINS]->(stream)
            RETURN stream
            """
            self.session.run(stream_query)
            node_count += 1
            rel_count += 1
            logger.info(f"  📌 Created stream: {stream}")
            
            for paper, subjects in papers.items():
                # Create paper node
                paper_id = f"{stream_id}_{paper.replace(' ', '_').lower()}"
                paper_query = f"""
                MERGE (paper:Topic {{id: "{paper_id}", name: "{paper}", level: "paper"}})
                MERGE (stream:Topic {{id: "{stream_id}"}})
                MERGE (stream)-[:CONTAINS]->(paper)
                RETURN paper
                """
                self.session.run(paper_query)
                node_count += 1
                rel_count += 1
                logger.info(f"    📄 Created paper: {paper}")
                
                for subject, topics in subjects.items():
                    # Create subject node
                    subject_id = f"{paper_id}_{subject.replace(' ', '_').lower()}"
                    subject_query = f"""
                    MERGE (subject:Topic {{id: "{subject_id}", name: "{subject}", level: "subject"}})
                    MERGE (paper:Topic {{id: "{paper_id}"}})
                    MERGE (paper)-[:CONTAINS]->(subject)
                    RETURN subject
                    """
                    self.session.run(subject_query)
                    node_count += 1
                    rel_count += 1
                    logger.info(f"      📚 Created subject: {subject}")
                    
                    for topic in topics:
                        # Create topic node
                        topic_id = f"{subject_id}_{topic.replace(' ', '_').lower()[:30]}"
                        topic_query = f"""
                        MERGE (topic:Topic {{id: "{topic_id}", name: "{topic}", level: "topic"}})
                        MERGE (subject:Topic {{id: "{subject_id}"}})
                        MERGE (subject)-[:CONTAINS]->(topic)
                        RETURN topic
                        """
                        self.session.run(topic_query)
                        node_count += 1
                        rel_count += 1
        
        logger.info(f"✅ Created {node_count} nodes and {rel_count} relationships")
        return node_count, rel_count
    
    def verify_structure(self):
        """Verify the created structure."""
        # Count all nodes
        result = self.session.run("MATCH (t:Topic) RETURN COUNT(t) as count")
        node_count = result.single()["count"]
        
        # Count all relationships
        result = self.session.run("MATCH (t:Topic)-[r:CONTAINS]->(t2:Topic) RETURN COUNT(r) as count")
        rel_count = result.single()["count"]
        
        logger.info(f"📊 Verification: {node_count} nodes, {rel_count} CONTAINS relationships")
        
        # Show structure
        result = self.session.run("""
            MATCH (root:Topic {level: "root"})-[:CONTAINS]->(stream:Topic)-[:CONTAINS]->(paper:Topic)
            RETURN DISTINCT root.name, COUNT(stream) as streams, COUNT(paper) as papers
        """)
        for record in result:
            logger.info(f"  Root: {record['root.name']}, Streams: {record['streams']}, Papers: {record['papers']}")


def bootstrap_syllabus():
    """Main bootstrap function."""
    logger.info("="*60)
    logger.info("🚀 UPSC Syllabus Bootstrap Started")
    logger.info("="*60)
    
    builder = UPSCSyllabusBuilder(
        uri=settings.NEO4J_URI,
        user=settings.NEO4J_USER,
        password=settings.NEO4J_PASSWORD
    )
    
    try:
        # Optional: Clear existing (comment out to preserve existing data)
        builder.clear_existing_syllabus()
        
        # Create structure
        nodes, rels = builder.create_nodes_and_relationships()
        
        # Verify
        builder.verify_structure()
        
        logger.info("="*60)
        logger.info("✅ Bootstrap Complete!")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"❌ Bootstrap Failed: {e}", exc_info=True)
        raise
    finally:
        builder.close()


if __name__ == "__main__":
    bootstrap_syllabus()
