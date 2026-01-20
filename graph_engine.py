import pandas as pd
import networkx as nx
import numpy as np
import os
import json
from networkx.readwrite import json_graph

class AadhaarGNNEngine:
    def __init__(self, data_path):
        self.data_path = data_path
        self.graph = nx.Graph()
        self.df = None

    def load_data(self):
        print(f"Loading data from {self.data_path}...")
        self.df = pd.read_csv(self.data_path)
        self.df.columns = self.df.columns.str.strip()
        self.df['Total_Enrolments'] = self.df['age_0_5'] + self.df['age_5_17'] + self.df['age_18_greater']
        self.df['Adult_Ratio'] = self.df['age_18_greater'] / self.df['Total_Enrolments'].replace(0, 1)
        self.df['district'] = self.df['district'].str.upper().str.strip()

    def build_graph_topology(self):
        print("Constructing GNN Topology...")
        # Nodes: Pincodes
        # Edges: District Connectivity (Clique/Star)
        
        pincode_profile = self.df.groupby('pincode').agg({
            'state': 'first',
            'district': 'first',
            'Total_Enrolments': 'sum',
            'age_18_greater': 'sum'
        }).reset_index()
        
        pincode_profile['Adult_Ratio'] = pincode_profile['age_18_greater'] / pincode_profile['Total_Enrolments']
        
        # 1. Initialize Nodes (Feature: Risk Score 0)
        for _, row in pincode_profile.iterrows():
            # Initial Feature Vector X_v = [Adult_Ratio, Volume_Normalized]
            raw_risk = 0.0
            if row['Adult_Ratio'] > 0.4: raw_risk = 0.8
            
            self.graph.add_node(
                str(row['pincode']), 
                district=row['district'],
                # Embeddings / Features
                h_0=float(raw_risk),    # Initial hidden state (Risk)
                adult_ratio=float(row['Adult_Ratio']),
                type='pincode'
            )

        # 2. Build Edges (Spatial Message Passing Channels)
        districts = pincode_profile['district'].unique()
        for dist in districts:
            dist_node = f"DIST_{dist}"
            self.graph.add_node(dist_node, type='district', h_0=0.0)
            
            pins_in_dist = pincode_profile[pincode_profile['district'] == dist]['pincode'].tolist()
            for pin in pins_in_dist:
                # Add edge
                self.graph.add_edge(dist_node, str(pin))
                
        print(f"Graph Topology Built: {self.graph.number_of_nodes()} Nodes, {self.graph.number_of_edges()} Edges")

    def run_message_passing(self, hops=2):
        """
        Simulates GNN Message Passing (Graph Convolution).
        h_v^(k) = MEAN(h_u^(k-1) for u in Neighbors(v))
        """
        print(f"Executing GNN Message Passing ({hops} Hops)...")
        
        # Normalize weights
        alpha = 0.5 # Self-loop weight
        
        for k in range(1, hops + 1):
            print(f" - Layer {k} Convolution...")
            new_states = {}
            
            for node in self.graph.nodes():
                # Aggregate Neighbor States
                neighbors = list(self.graph.neighbors(node))
                if not neighbors:
                    new_states[node] = self.graph.nodes[node][f'h_{k-1}']
                    continue
                
                neighbor_risk_sum = sum([self.graph.nodes[n][f'h_{k-1}'] for n in neighbors])
                neighbor_avg = neighbor_risk_sum / len(neighbors)
                
                # Update Rule: h_v^k = alpha * h_v^(k-1) + (1-alpha) * Neighbor_Avg
                current_val = self.graph.nodes[node][f'h_{k-1}']
                new_h = (alpha * current_val) + ((1 - alpha) * neighbor_avg)
                
                new_states[node] = new_h
            
            # Apply update
            nx.set_node_attributes(self.graph, new_states, f'h_{k}')
            
        print("GNN Forward Pass Complete.")

    def export_graph_json(self):
        # Use simple attributes for JSON
        for n in self.graph.nodes():
            self.graph.nodes[n]['risk_score'] = self.graph.nodes[n].get('h_2', 0) # Final GNN embedding
            
        data = json_graph.node_link_data(self.graph)
        with open("aadhaar_graph.json", "w") as f:
            json.dump(data, f)
        print("Knowledge Graph Exported.")

if __name__ == "__main__":
    file_path = "d:/UIDAI HACATHON/api_data_aadhar_enrolment/api_data_aadhar_enrolment/api_data_aadhar_enrolment_0_500000.csv"
    if os.path.exists(file_path):
        gnn = AadhaarGNNEngine(file_path)
        gnn.load_data()
        gnn.build_graph_topology()
        gnn.run_message_passing(hops=2)
        gnn.export_graph_json()
    else:
        print("Data file not found.")
