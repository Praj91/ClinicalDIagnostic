import os
from graphviz import Digraph

# Configuration
graphviz_path = r'C:\Program Files\Graphviz\bin' 
os.environ["PATH"] += os.pathsep + graphviz_path

def create_base_graph(title):
    dot = Digraph(comment=title)
    dot.attr(dpi='300', rankdir='TB', nodesep='0.5', ranksep='0.5', fontname='Helvetica,Arial,sans-serif')
    
    # Global Styles
    dot.attr('node', fontname='Helvetica,Arial,sans-serif', fontsize='11', shape='box', 
             style='filled, rounded', color='#333333', fillcolor='#fdfdfd', penwidth='1.2')
    dot.attr('edge', fontname='Helvetica,Arial,sans-serif', fontsize='9', color='#666666', 
             arrowsize='0.8', arrowhead='vee')
    return dot

# --- PHASE 1: MACRO SEGMENTATION ---
p1 = create_base_graph('Phase 1')
p1.node('A', 'Total Clinical Labs (2018)\nN=14,340', fillcolor='#D1E8FF')
p1.node('B', 'PCA Projection\n90% Variance Capture', fillcolor='#FADADD')
p1.node('C', 'KMeans Clustering #1\n(K=16)', fillcolor='#EEEEEE')
p1.node('D', 'Whales / High Volume\nN=26\n(Quest, LabCorp, Systems)', shape='ellipse', fillcolor='#FFFFFF')
p1.node('E', 'To Phase 2:\nMid-Volume Clusters\nN=14314', style='dashed, rounded')

p1.edge('A', 'B')
p1.edge('B', 'C')
p1.edge('C', 'D', label='High Volume Filter')
p1.edge('C', 'E', label='Remaining Labs')
p1.render('phase_1', format='png', cleanup=True)

# --- PHASE 2: MID-VOLUME REFINING ---
p2 = create_base_graph('Phase 2')
p2.node('E_in', 'Input: Mid-Volume Labs\n(From Phase 1)', style='dashed, rounded')
p2.node('F', 'KMeans Clustering #2\n(K=16)', fillcolor='#EEEEEE')
p2.node('G', 'Behavioral Small Clusters\n(Specialized Hubs)\n8 clusters, 26 Labs', shape='ellipse', fillcolor='#FFFFFF')
p2.node('H', 'Behavioral Large Clusters\n6 clusters, 2,084 Labs', shape='ellipse', fillcolor='#FFFFFF')
p2.node('I', 'To Phase 3:\n"The Generalists\nN=12204"', style='dashed, rounded', fillcolor='#FFF9C4')

p2.edge('E_in', 'F')
p2.edge('F', 'G')
p2.edge('F', 'H')
p2.edge('F', 'I', label='Isolate Massive Clusters')
p2.render('phase_2', format='png', cleanup=True)

# --- PHASE 3: MICRO LAB GRANULARITY ---
p3 = create_base_graph('Phase 3')
p3.node('I_in', 'Input: Generalist Population\n(Micro Labs) 12,204 Labs', style='dashed, rounded', fillcolor='#FFF9C4')
p3.node('J', 'KMeans Clustering #3\n(K=25)', fillcolor='#C8E6C9')

# Final Leaf Nodes
leaves = {
    'K': 'Standard Primary Care\n(405)\nCluster 14 ',
    'L': 'Surgical Pathology/ Oncology\n(11,406)\nCluster 0,2,11,17,24,25',
    'M': 'Hematology/Immunology\n(266)\nCluster 7',
    'N': 'Infectious Disease/Womens Health\n(49)\nCluster 1',
    'O': 'Multi-disciplinary/Pathology\n(58)\n Cluster 19',
    'P': '14 Specialized Lone Clusters'
}

for key, label in leaves.items():
    p3.node(key, label, shape='none', style='')
    p3.edge('J', key)

p3.edge('I_in', 'J')
p3.render('phase_3', format='png', cleanup=True)

print("Three images generated: phase_1.png, phase_2.png, phase_3.png")