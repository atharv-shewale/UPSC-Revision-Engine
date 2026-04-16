import sys
import os

# Add parent directory to path to import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.graph_service import graph_service
from app.core.config import settings

UPSC_SYLLABUS = {
    "Polity": [
        "Historical Underpinnings",
        "Evolution of Constitution",
        "Fundamental Rights",
        "Directive Principles of State Policy",
        "Parliament and State Legislatures",
        "Panchayati Raj",
        "Constitutional Bodies"
    ],
    "History": [
        "Indus Valley Civilization",
        "Vedic Period",
        "Mauryan Empire",
        "Gupta Empire",
        "Mughal Empire",
        "British Rule in India",
        "Freedom Struggle"
    ],
    "Economics": [
        "National Income Accounting",
        "Inflation and Business Cycles",
        "Monetary Policy",
        "Fiscal Policy",
        "Banking System",
        "Inclusive Growth",
        "Sustainable Development"
    ],
    "Geography": [
        "Physical Geography of India",
        "Climatology",
        "Geomorphology",
        "Indian Subcontinent",
        "Natural Resources",
        "Environmental Ecology"
    ]
}

def seed():
    print("Starting Knowledge Graph Seeding...")
    try:
        for parent, children in UPSC_SYLLABUS.items():
            parent_id = parent.lower().replace(" ", "_")
            print(f"Creating parent node: {parent}")
            graph_service.create_syllabus_node(parent_id, parent, level=1)
            
            for child in children:
                child_id = child.lower().replace(" ", "_")
                print(f"  Creating child node: {child}")
                graph_service.create_syllabus_node(child_id, child, level=2)
                graph_service.create_relationship(parent_id, child_id, "CONTAINS")
        
        print("Knowledge Graph Seeding Completed Successfully!")
    except Exception as e:
        print(f"Error seeding graph: {e}")
    finally:
        graph_service.close()

if __name__ == "__main__":
    seed()
