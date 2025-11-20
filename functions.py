# -*- coding: utf-8 -*-
"""
EPANET Network Analysis System
Fixed and restructured version with registry support
"""
# Install required packages
# Note: automated `pip install` calls removed so this file can be imported safely.
# Install dependencies manually or via `requirements.txt`:
# pip install -q --upgrade plotly kaleido epyt-flow networkx scipy matplotlib
# Import necessary libraries
import os
import re
import json
import math
import warnings
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib import cm
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Polygon
from scipy.interpolate import griddata
from scipy.spatial import ConvexHull
from collections import Counter
from dataclasses import dataclass
from enum import Enum
import base64, json, requests, sys
from typing import Dict, List, Union, Tuple, Optional
try:
    from epyt import epanet
except ImportError:
    raise ImportError("Please install 'epyt-flow': pip install epyt-flow")
warnings.filterwarnings('ignore')
# Fix for datetime.utcnow() deprecation in Python 3.12+
import datetime
import sys
if sys.version_info >= (3, 12):
    try:
        import jupyter_client.session
        original_utcnow = datetime.datetime.utcnow
        datetime.datetime.utcnow = lambda: datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    except:
        pass
# Additional imports for the new function
import base64
import subprocess
# ============================================================
# Data Layer
# ============================================================
class EPANETToJSON:
    """Convert EPANET INP and RPT files to JSON format"""
  
    def __init__(self):
        self.data = {}
        self.skip_header_for_current_section = False
    def parse_inp(self, file_path):
        """Parse INP file and extract main sections"""
        self.data = {'type': 'INP', 'sections': {}}
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        current_section = None
        current_id = None
        for line in lines:
            line = line.strip()
            if not line or line.startswith(';'):
                continue
            # Determine new section
            if line.startswith('[') and line.endswith(']'):
                current_section = line[1:-1].strip().upper()
                if current_section not in self.data['sections']:
                    self.data['sections'][current_section] = {}
                # Determine if this section has a header line to skip
                if current_section in ['JUNCTIONS', 'RESERVOIRS', 'PIPES', 'TANKS', 'PUMPS', 'VALVES']:
                    self.skip_header_for_current_section = True
                else:
                    self.skip_header_for_current_section = False
                continue
           
            if current_section:
                if self.skip_header_for_current_section:
                    self.skip_header_for_current_section = False
                    continue # Skip this line (it's the header)
                fields = re.split(r'\s+|;', line)
                fields = [f for f in fields if f.strip()]
                if not fields:
                    continue
                # For sections like PATTERNS and CURVES, follow ID
                if current_section in ['PATTERNS', 'CURVES']:
                    if len(fields) >= 1:
                        current_id = fields[0]
                        if current_id not in self.data['sections'][current_section]:
                            self.data['sections'][current_section][current_id] = []
                        self.data['sections'][current_section][current_id].extend(fields[1:])
                else:
                    # For other sections like JUNCTIONS, PIPES, etc.: each line is a record
                    if len(fields) >= 1:
                        record_id = fields[0]
                        self.data['sections'][current_section][record_id] = fields[1:]
        # Extract nodes: JUNCTIONS, RESERVOIRS, TANKS
        nodes = {}
        if 'JUNCTIONS' in self.data['sections']:
            for id_, props in self.data['sections']['JUNCTIONS'].items():
                nodes[id_] = {
                    'type': 'Junction',
                    'elevation': float(props[0]) if props else None,
                    'base_demand': float(props[1]) if len(props) > 1 else 0,
                    'pattern': props[2] if len(props) > 2 else None,
                    'coordinates': self._get_coordinates(id_)
                }
        if 'RESERVOIRS' in self.data['sections']:
            for id_, props in self.data['sections']['RESERVOIRS'].items():
                nodes[id_] = {
                    'type': 'Reservoir',
                    'total_head': float(props[0]) if props else None,
                    'head_pattern': props[1] if len(props) > 1 else None,
                    'coordinates': self._get_coordinates(id_)
                }
        if 'TANKS' in self.data['sections']:
            for id_, props in self.data['sections']['TANKS'].items():
                nodes[id_] = {
                    'type': 'Tank',
                    'elevation': float(props[0]) if props else None,
                    'initial_level': float(props[1]) if len(props) > 1 else None,
                    'min_level': float(props[2]) if len(props) > 2 else None,
                    'max_level': float(props[3]) if len(props) > 3 else None,
                    'diameter': float(props[4]) if len(props) > 4 else None,
                    'coordinates': self._get_coordinates(id_)
                }
        self.data['nodes'] = nodes
        # Extract links: PIPES, PUMPS, VALVES
        links = {}
        if 'PIPES' in self.data['sections']:
            for id_, props in self.data['sections']['PIPES'].items():
                links[id_] = {
                    'type': 'Pipe',
                    'start_node': props[0] if props else None,
                    'end_node': props[1] if len(props) > 1 else None,
                    'length': float(props[2]) if len(props) > 2 else None,
                    'diameter': float(props[3]) if len(props) > 3 else None,
                    'roughness': float(props[4]) if len(props) > 4 else None
                }
        if 'PUMPS' in self.data['sections']:
            for id_, props in self.data['sections']['PUMPS'].items():
                links[id_] = {
                    'type': 'Pump',
                    'start_node': props[0] if props else None,
                    'end_node': props[1] if len(props) > 1 else None,
                    'pump_curve': props[2] if len(props) > 2 else None
                }
        if 'VALVES' in self.data['sections']:
            for id_, props in self.data['sections']['VALVES'].items():
                links[id_] = {
                    'type': 'Valve',
                    'start_node': props[0] if props else None,
                    'end_node': props[1] if len(props) > 1 else None,
                    'diameter': float(props[2]) if len(props) > 2 else None,
                    'valve_type': props[3] if len(props) > 3 else None,
                    'setting': props[4] if len(props) > 4 else None
                }
        self.data['links'] = links
        # Patterns and curves
        self.data['patterns'] = self.data['sections'].get('PATTERNS', {})
        self.data['curves'] = self.data['sections'].get('CURVES', {})
    def _get_coordinates(self, node_id):
        """Extract coordinates for a specific node"""
        coords = self.data['sections'].get('COORDINATES', {})
        for nid, cprops in coords.items():
            if nid == node_id and len(cprops) >= 2:
                return {'x': float(cprops[0]), 'y': float(cprops[1])}
        return None
    def parse_report(self, file_path):
        """Parse RPT file and extract results"""
        self.data = {
            'type': 'REPORT',
            'summary': {'input_file': None, 'run_date': None},
            'link_node_table': [],
            'results': {'nodes': {}, 'links': {}}
        }
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        current_time = None
        current_type = None
        in_table = False
        header = []
        in_link_node_table = False
        debug_lines = []
        for i, line in enumerate(lines):
            line = line.strip()
            if not line or line.startswith(';') or line.startswith('***'):
                continue
            # Extract run date and input file
            date_match = re.match(r'Page \d+ ([\d-]+) [\d:]+', line)
            if date_match:
                self.data['summary']['run_date'] = date_match.group(1)
                continue
            input_match = re.search(r'Input File: (.+)', line)
            if input_match:
                self.data['summary']['input_file'] = input_match.group(1).strip()
                continue
            # Start of Link-Node Table
            if 'Link - Node Table:' in line:
                in_link_node_table = True
                continue
            # End of table
            if in_link_node_table and line.startswith('Page') and '(continued)' not in line:
                in_link_node_table = False
                continue
            # Link-Node table header
            if in_link_node_table and re.match(r'^Link\s+Start\s+End\s+Length\s+Diameter', line):
                header = ['link_id', 'start_node', 'end_node', 'length_ft', 'diameter_in']
                continue
            # Link-Node data
            if in_link_node_table and re.match(r'^\d{4}', line):
                fields = [f.strip() for f in re.split(r'\s{2,}', line) if f.strip()]
                if len(fields) >= 5:
                    try:
                        link_entry = {
                            'link_id': fields[0],
                            'start_node': fields[1],
                            'end_node': fields[2],
                            'length_ft': float(fields[3]),
                            'diameter_in': float(fields[4])
                        }
                        self.data['link_node_table'].append(link_entry)
                    except ValueError:
                        debug_lines.append(f"Error in Link-Node {i}: {line}")
                continue
            # Node/Link Results
            node_match = re.match(r'Node Results(:\s*\(continued\))?:', line)
            if node_match:
                current_time = current_time or 'default'
                current_type = 'nodes'
                in_table = False
                header = []
                continue
            link_match = re.match(r'Link Results(:\s*\(continued\))?:', line)
            if link_match:
                current_time = current_time or 'default'
                current_type = 'links'
                in_table = False
                header = []
                continue
            time_match = re.match(r'Node Results at ([\d:.]+)\s*hrs?:', line)
            if time_match:
                current_time = time_match.group(1)
                current_type = 'nodes'
                in_table = False
                header = []
                continue
            time_match_link = re.match(r'Link Results at ([\d:.]+)\s*hrs?:', line)
            if time_match_link:
                current_time = time_match_link.group(1)
                current_type = 'links'
                in_table = False
                header = []
                continue
            # Table header
            if current_type and re.match(r'^(Node|Link)\s+(Demand|Flow)', line):
                in_table = True
                if current_type == 'nodes':
                    header = ['id', 'demand', 'head', 'pressure', 'quality']
                else:
                    header = ['id', 'flow', 'velocity', 'headloss', 'status']
                continue
            # Units - ignore
            if current_type and re.match(r'^ID\s+(GPM|ft|psi|fps|ft/Kft)', line):
                continue
            # Separator ----
            if re.match(r'^-{5,}', line):
                continue
            if in_table and current_time and len(header) > 0:
                fields = [f.strip() for f in re.split(r'\s{2,}', line) if f.strip()]
                if len(fields) >= 2:
                    id_ = fields[0]
                    values = {}
                    for j, h in enumerate(header[1:], 1):
                        if j < len(fields):
                            try:
                                if h == 'status':
                                    values[h] = fields[j].lower()
                                else:
                                    values[h] = float(fields[j])
                            except ValueError:
                                values[h] = fields[j]
                    if current_type == 'nodes':
                        if current_time not in self.data['results']['nodes']:
                            self.data['results']['nodes'][current_time] = {}
                        self.data['results']['nodes'][current_time][id_] = values
                    else:
                        if current_time not in self.data['results']['links']:
                            self.data['results']['links'][current_time] = {}
                        self.data['results']['links'][current_time][id_] = values
        if debug_lines:
            print("Notes:", debug_lines)
    def convert_to_json(self, input_file, output_file):
        """Main conversion to JSON"""
        if input_file.endswith('.inp'):
            self.parse_inp(input_file)
        elif input_file.endswith('.rpt'):
            self.parse_report(input_file)
        else:
            raise ValueError("File must be .inp or .rpt")
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=4)
        print(f"Successfully converted to {output_file}")
        return self.data
import os
class DataLayer:
    """Data layer for processing EPANET data"""
    def __init__(self):
        self.data = {'network': None, 'report': None, 'graph': None, 'communities': None}
        self.epanet_model = None
    def convert_inp_to_json(self, inp_path, output_path):
        """Convert INP file to JSON"""
        converter = EPANETToJSON()
        self.data['network'] = converter.convert_to_json(inp_path, output_path)
        return self.data['network']
    def convert_rpt_to_json(self, rpt_path, output_path):
        """Convert RPT file to JSON"""
        converter = EPANETToJSON()
        self.data['report'] = converter.convert_to_json(rpt_path, output_path)
        return self.data['report']
    def parse_json_network(self, json_path):
        """JSON Parser: Read network JSON"""
        with open(json_path, 'r', encoding='utf-8') as f:
            self.data['network'] = json.load(f)
        print(f"Read network JSON from {json_path}")
        return self.data['network']
    def parse_json_report(self, json_path):
        """JSON Parser: Read report JSON"""
        with open(json_path, 'r', encoding='utf-8') as f:
            self.data['report'] = json.load(f)
        print(f"Read report JSON from {json_path}")
        return self.data['report']
    def load_epanet_model(self, inp_path):
        """EPANET Integration: Load model with EPyT"""
        try:
            self.epanet_model = epanet(inp_path)
            print(f"Loaded EPANET model from {inp_path}")
            print(f"Nodes: {self.epanet_model.getNodeCount()}")
            print(f"Links: {self.epanet_model.getLinkCount()}")
            return self.epanet_model
        except Exception as e:
            print(f"Error loading EPANET: {e}")
            return None
    def build_graph(self):
        """Graph Builder: Convert network to NetworkX Graph"""
        if not self.data['network']:
            print("Network must be loaded first")
            return None
        G = nx.Graph()
        # Add nodes
        for node_id, node_props in self.data['network']['nodes'].items():
            G.add_node(node_id, **node_props)
        # Add links
        for link_id, link_props in self.data['network']['links'].items():
            start = link_props['start_node']
            end = link_props['end_node']
            if start and end:
                G.add_edge(start, end, link_id=link_id, **{k: v for k, v in link_props.items() if k not in ['start_node', 'end_node']})
        self.data['graph'] = G
        print(f"Built Graph with {G.number_of_nodes()} nodes and {G.number_of_edges()} edges")
        return G
    def detect_communities(self, method='louvain'):
        """Community Detection: Divide network into communities"""
        if not self.data['graph']:
            print("Graph must be built first")
            return None
        G = self.data['graph']
        communities_list = []
        if method == 'louvain':
            comm_sets = nx.community.louvain_communities(G)
        elif method == 'girvan':
            comp = nx.algorithms.community.girvan_newman(G)
            iter_comp = iter(comp)
            comm_sets = next(iter_comp)
        elif method == 'label':
            comm_sets = nx.algorithms.community.label_propagation_communities(G)
        else:
            print("Unsupported method. Options: 'louvain', 'girvan', 'label'")
            return None
        # Group elements for each community
        network = self.data['network']
        nodes_data = network['nodes']
        links_data = network['links']
        curves_data = network['curves']
        for i, comm_nodes in enumerate(comm_sets):
            comm_id = f'community{i+1}'
            comm_data = {
                'junctions': {},
                'pipes': {},
                'valves': {},
                'pumps': {},
                'tanks': {},
                'reservoirs': {}
            }
            # Add Junctions in the community
            for node_id in comm_nodes:
                if node_id in nodes_data:
                    node_type = nodes_data[node_id]['type']
                    if node_type == 'Junction':
                        comm_data['junctions'][node_id] = nodes_data[node_id]
                    elif node_type == 'Tank':
                        comm_data['tanks'][node_id] = nodes_data[node_id]
                    elif node_type == 'Reservoir':
                        comm_data['reservoirs'][node_id] = nodes_data[node_id]
            # Add Pipes, Valves, Pumps in the community
            for link_id, link_props in links_data.items():
                start = link_props.get('start_node')
                end = link_props.get('end_node')
                if start in comm_nodes and end in comm_nodes:
                    link_type = link_props['type']
                    if link_type == 'Pipe':
                        comm_data['pipes'][link_id] = link_props
                    elif link_type == 'Valve':
                        comm_data['valves'][link_id] = link_props
                    elif link_type == 'Pump':
                        curve_id = link_props.get('pump_curve')
                        curve_points = []
                        if curve_id and curve_id in curves_data:
                            curve_points = curves_data[curve_id]
                            if len(curve_points) % 2 == 0:
                                curve_points = [[curve_points[j], curve_points[j+1]] for j in range(0, len(curve_points), 2)]
                        pump_props = link_props.copy()
                        pump_props['curve_points'] = curve_points
                        comm_data['pumps'][link_id] = pump_props
            community_dict = {comm_id: comm_data}
            communities_list.append(community_dict)
        self.data['communities'] = communities_list
        num_communities = len(communities_list)
        print(f"Detected {num_communities} communities using {method}")
        for comm in communities_list:
            comm_id = list(comm.keys())[0]
            comm_data = list(comm.values())[0]
            print(f"{comm_id}: {len(comm_data['junctions'])} junctions, {len(comm_data['pipes'])} pipes, {len(comm_data['valves'])} valves, {len(comm_data['pumps'])} pumps, {len(comm_data['tanks'])} tanks, {len(comm_data['reservoirs'])} reservoirs")
        return communities_list
    def set_pipe_attribute(self, pipe_id, attribute, value):
        """Set pipe attribute in the network data"""
        if not self.data['network']:
            print("Network must be loaded first")
            return False
       
        if 'links' in self.data['network'] and pipe_id in self.data['network']['links']:
            self.data['network']['links'][pipe_id][attribute] = value
            print(f"Set pipe {pipe_id} {attribute} = {value}")
            return True
        else:
            print(f"Pipe {pipe_id} not found")
            return False
   
    def set_node_attribute(self, node_id, attribute, value):
        """Set node attribute in the network data"""
        if not self.data['network']:
            print("Network must be loaded first")
            return False
           
        if 'nodes' in self.data['network'] and node_id in self.data['network']['nodes']:
            self.data['network']['nodes'][node_id][attribute] = value
            print(f"Set node {node_id} {attribute} = {value}")
            return True
        else:
            print(f"Node {node_id} not found")
            return False
   
    def set_pump_attribute(self, pump_id, attribute, value):
        """Set pump attribute in the network data"""
        if not self.data['network']:
            print("Network must be loaded first")
            return False
           
        if 'links' in self.data['network'] and pump_id in self.data['network']['links']:
            self.data['network']['links'][pump_id][attribute] = value
            print(f"Set pump {pump_id} {attribute} = {value}")
            return True
        else:
            print(f"Pump {pump_id} not found")
            return False
   
    def set_valve_attribute(self, valve_id, attribute, value):
        """Set valve attribute in the network data"""
        if not self.data['network']:
            print("Network must be loaded first")
            return False
           
        if 'links' in self.data['network'] and valve_id in self.data['network']['links']:
            self.data['network']['links'][valve_id][attribute] = value
            print(f"Set valve {valve_id} {attribute} = {value}")
            return True
        else:
            print(f"Valve {valve_id} not found")
            return False
   
    def save_data_to_json(self, output_path):
        """Save all data (network, report, Graph, communities) to a single JSON file"""
        if self.data['graph']:
            graph_dict = nx.node_link_data(self.data['graph'])
            self.data['graph'] = graph_dict
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=4)
        print(f"Saved all data (including communities) to {output_path}")
   
    def save_network_to_inp(self, output_path):
        """Save network data back to INP file format"""
        if not self.data['network']:
            print("Network must be loaded first")
            return False
       
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("[TITLE]\n")
                f.write(f"Modified Network - {output_path}\n\n")
               
                # Write junctions
                if 'nodes' in self.data['network']:
                    f.write("[JUNCTIONS]\n")
                    f.write("ID\t\tElevation\tDemand\tPattern\n")
                    for node_id, node_data in self.data['network']['nodes'].items():
                        elevation = node_data.get('elevation', 0)
                        demand = node_data.get('demand', 0)
                        pattern = node_data.get('pattern', '')
                        f.write(f"{node_id}\t\t{elevation}\t\t{demand}\t{pattern}\n")
                    f.write("\n")
               
                # Write pipes
                if 'links' in self.data['network']:
                    f.write("[PIPES]\n")
                    f.write("ID\t\tNode1\tNode2\tLength\tDiameter\tRoughness\tMinorLoss\tStatus\n")
                    for link_id, link_data in self.data['network']['links'].items():
                        if link_data.get('type', 'pipe') == 'pipe':
                            node1 = link_data.get('start_node', '')
                            node2 = link_data.get('end_node', '')
                            length = link_data.get('length', 100)
                            diameter = link_data.get('diameter', 300)
                            roughness = link_data.get('roughness', 0.01)
                            minor_loss = link_data.get('minor_loss', 0)
                            status = link_data.get('status', 'OPEN')
                            f.write(f"{link_id}\t\t{node1}\t{node2}\t{length}\t{diameter}\t{roughness}\t{minor_loss}\t{status}\n")
                    f.write("\n")
               
                # Write coordinates
                if 'coordinates' in self.data['network']:
                    f.write("[COORDINATES]\n")
                    f.write("ID\t\tX-Coord\tY-Coord\n")
                    for node_id, coords in self.data['network']['coordinates'].items():
                        x = coords.get('x', 0)
                        y = coords.get('y', 0)
                        f.write(f"{node_id}\t\t{x}\t{y}\n")
                    f.write("\n")
               
                f.write("[OPTIONS]\n")
                f.write("Units\t\tLPS\n")
                f.write("Headloss\tH-W\n\n")
               
                f.write("[END]\n")
           
            print(f"Network saved to INP file: {output_path}")
            return True
           
        except Exception as e:
            print(f"Error saving INP file: {e}")
            return False
# ============================================================
# Analysis Layer
# ============================================================
class AnalysisLayer:
    """Analysis Layer - Performs advanced analysis on EPANET data"""
    def __init__(self, data_layer):
        self.data_layer = data_layer
        self.analysis_results = {}
        self.communities = None
    def set_communities(self, communities):
        self.communities = communities
        print(f"\n[Analysis Layer] Communities set: {len(communities)}")
        return self
    def _get_community_nodes(self, community_name):
        """Get all nodes in a specific community"""
        if not self.communities:
            print("Warning: No communities available")
            return set()
        for community_dict in self.communities:
            if community_name in community_dict:
                comm_data = community_dict[community_name]
                nodes = set()
                nodes.update(comm_data.get('junctions', {}).keys())
                nodes.update(comm_data.get('tanks', {}).keys())
                nodes.update(comm_data.get('reservoirs', {}).keys())
                return nodes
        print(f"Community '{community_name}' not found")
        return set()
    def _get_community_pipes(self, community_name):
        """Get all pipes in a specific community"""
        if not self.communities:
            return set()
        for community_dict in self.communities:
            if community_name in community_dict:
                comm_data = community_dict[community_name]
                return set(comm_data.get('pipes', {}).keys())
        return set()
    def _get_subgraph_for_community(self, community_name):
        """Get subgraph for a specific community"""
        G = self.data_layer.data['graph']
        nodes = self._get_community_nodes(community_name)
        if not nodes:
            return None
        return G.subgraph(nodes).copy()
    def analyze_network_topology(self, community_name=None):
        """Analyze basic network structure"""
        print(f"\n[Analysis Layer] Analyzing network topology...")
        if not self.data_layer.data['graph']:
            print("Graph must be built first in DataLayer")
            return None
        if community_name:
            G = self._get_subgraph_for_community(community_name)
            if G is None:
                return None
            scope = f"(Community: {community_name})"
        else:
            G = self.data_layer.data['graph']
            scope = "(Entire Network)"
        network = self.data_layer.data['network']
        print(f"Scope: {scope}")
        topology = {
            'scope': scope,
            'total_nodes': G.number_of_nodes(),
            'total_links': G.number_of_edges(),
            'junctions': len([n for n, d in G.nodes(data=True) if d.get('type') == 'Junction']),
            'reservoirs': len([n for n, d in G.nodes(data=True) if d.get('type') == 'Reservoir']),
            'tanks': len([n for n, d in G.nodes(data=True) if d.get('type') == 'Tank']),
            'pipes': len([e for e in G.edges(data=True) if e[2].get('type') == 'Pipe']),
            'pumps': len([e for e in G.edges(data=True) if e[2].get('type') == 'Pump']),
            'valves': len([e for e in G.edges(data=True) if e[2].get('type') == 'Valve']),
            'average_degree': sum(dict(G.degree()).values()) / G.number_of_nodes() if G.number_of_nodes() > 0 else 0,
            'density': nx.density(G),
            'is_connected': nx.is_connected(G),
            'num_connected_components': nx.number_connected_components(G)
        }
        if not topology['is_connected']:
            components = list(nx.connected_components(G))
            topology['component_sizes'] = [len(c) for c in components]
        key = f'topology_{community_name}' if community_name else 'topology'
        self.analysis_results[key] = topology
        print(f"Nodes: {topology['total_nodes']}, Links: {topology['total_links']}, "
              f"Avg Degree: {topology['average_degree']:.2f}")
        return topology
    def calculate_network_metrics(self, community_name=None):
        """Calculate advanced network metrics"""
        print(f"\n[Analysis Layer] Calculating network metrics...")
        if not self.data_layer.data['graph']:
            print("Graph must be built first")
            return None
        if community_name:
            G = self._get_subgraph_for_community(community_name)
            if G is None:
                return None
            scope = f"(Community: {community_name})"
        else:
            G = self.data_layer.data['graph']
            scope = "(Entire Network)"
        print(f"Scope: {scope}")
        metrics = {
            'scope': scope,
            'diameter': None,
            'radius': None,
            'average_shortest_path': None,
            'global_efficiency': None,
            'degree_centrality': {},
            'betweenness_centrality': {},
            'closeness_centrality': {},
            'eigenvector_centrality': {},
            'clustering_coefficient': {}
        }
        if nx.is_connected(G):
            try:
                metrics['diameter'] = nx.diameter(G)
                metrics['radius'] = nx.radius(G)
                metrics['average_shortest_path'] = float(nx.average_shortest_path_length(G))
            except Exception as e:
                print(f"Warning: Cannot calculate some metrics: {e}")
        try:
            metrics['degree_centrality'] = nx.degree_centrality(G)
            metrics['betweenness_centrality'] = nx.betweenness_centrality(G, weight='length')
            metrics['closeness_centrality'] = nx.closeness_centrality(G)
            if nx.is_connected(G):
                metrics['eigenvector_centrality'] = nx.eigenvector_centrality(G, max_iter=1000)
            metrics['clustering_coefficient'] = nx.clustering(G)
            metrics['average_clustering'] = float(nx.average_clustering(G))
        except Exception as e:
            print(f"Warning in centrality calculation: {e}")
        try:
            metrics['global_efficiency'] = float(nx.global_efficiency(G))
        except:
            pass
        key = f'metrics_{community_name}' if community_name else 'metrics'
        self.analysis_results[key] = metrics
        avg_path_str = f"{metrics['average_shortest_path']:.2f}" if metrics['average_shortest_path'] is not None else 'N/A'
        print(f"Diameter={metrics['diameter']}, Avg Path={avg_path_str}")
        return metrics
    def identify_critical_nodes(self, top_n=10, method='betweenness', community_name=None):
        """Identify critical nodes based on centrality measures"""
        print(f"\n[Analysis Layer] Identifying critical nodes ({method})...")
        if community_name:
            scope = f"(Community: {community_name})"
            G = self._get_subgraph_for_community(community_name)
            if G is None:
                return None
        else:
            scope = "(Entire Network)"
            G = self.data_layer.data['graph']
        print(f"Scope: {scope}")
        metrics_key = f'metrics_{community_name}' if community_name else 'metrics'
        if metrics_key not in self.analysis_results:
            self.calculate_network_metrics(community_name)
        metrics = self.analysis_results[metrics_key]
        centrality_map = {
            'betweenness': metrics['betweenness_centrality'],
            'degree': metrics['degree_centrality'],
            'closeness': metrics['closeness_centrality'],
            'eigenvector': metrics['eigenvector_centrality']
        }
        if method not in centrality_map or not centrality_map[method]:
            print(f"Method {method} not available")
            return None
        centrality = centrality_map[method]
        critical_nodes = sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:top_n]
        key = f'critical_nodes_{method}_{community_name}' if community_name else f'critical_nodes_{method}'
        self.analysis_results[key] = critical_nodes
        print(f"Top {top_n} critical nodes ({method}):")
        for node, value in critical_nodes[:5]:
            print(f" {node}: {value:.4f}")
        return critical_nodes
    def identify_critical_pipes(self, top_n=10, criteria='betweenness', community_name=None):
        """Identify critical pipes based on centrality or hydraulic properties"""
        print(f"\n[Analysis Layer] Identifying critical pipes ({criteria})...")
        if community_name:
            scope = f"(Community: {community_name})"
            G = self._get_subgraph_for_community(community_name)
            if G is None:
                return None
            community_pipes = self._get_community_pipes(community_name)
        else:
            scope = "(Entire Network)"
            G = self.data_layer.data['graph']
            community_pipes = None
        print(f"Scope: {scope}")
        network = self.data_layer.data['network']
        if criteria == 'betweenness':
            edge_betweenness = nx.edge_betweenness_centrality(G, weight='length')
            critical_pipes = sorted(edge_betweenness.items(), key=lambda x: x[1], reverse=True)[:top_n]
            critical_pipes = [(f"{u}-{v}", val) for (u, v), val in critical_pipes]
        elif criteria == 'diameter':
            pipes_with_diameter = []
            for link_id, props in network['links'].items():
                if props['type'] == 'Pipe' and props.get('diameter'):
                    if community_pipes is None or link_id in community_pipes:
                        pipes_with_diameter.append((link_id, props['diameter']))
            critical_pipes = sorted(pipes_with_diameter, key=lambda x: x[1], reverse=True)[:top_n]
        elif criteria == 'length':
            pipes_with_length = []
            for link_id, props in network['links'].items():
                if props['type'] == 'Pipe' and props.get('length'):
                    if community_pipes is None or link_id in community_pipes:
                        pipes_with_length.append((link_id, props['length']))
            critical_pipes = sorted(pipes_with_length, key=lambda x: x[1], reverse=True)[:top_n]
        elif criteria == 'flow':
            if not self.data_layer.data['report']:
                print("Report must be loaded first for flow analysis")
                return None
            report = self.data_layer.data['report']
            times = list(report['results']['links'].keys())
            if not times:
                print("No flow data in report")
                return None
            first_time = times[0]
            flows = []
            for link_id, data in report['results']['links'][first_time].items():
                if community_pipes is None or link_id in community_pipes:
                    flows.append((link_id, abs(data.get('flow', 0))))
            critical_pipes = sorted(flows, key=lambda x: x[1], reverse=True)[:top_n]
        else:
            print(f"Unknown criteria: {criteria}")
            return None
        key = f'critical_pipes_{criteria}_{community_name}' if community_name else f'critical_pipes_{criteria}'
        self.analysis_results[key] = critical_pipes
        print(f"✓ Top {top_n} critical pipes ({criteria}):")
        for pipe, value in critical_pipes[:5]:
            print(f" {pipe}: {value:.4f}")
        return critical_pipes
    def analyze_pressure_distribution(self, time_step=None, community_name=None, threshold=20.0):
        """Analyze pressure distribution in the network"""
        print(f"\n[Analysis Layer] Analyzing pressure distribution...")
        if not self.data_layer.data['report']:
            print("Report must be loaded first")
            return None
        report = self.data_layer.data['report']
        times = list(report['results']['nodes'].keys())
        if not times:
            print("✗ No node data in report")
            return None
        if time_step is None:
            time_step = times[0]
        elif time_step not in report['results']['nodes']:
            print(f"Time step {time_step} not found. Available: {times}")
            return None
        nodes_data = report['results']['nodes'][time_step]
        if community_name:
            community_nodes = self._get_community_nodes(community_name)
            if not community_nodes:
                return None
            pressures = {node: data.get('pressure', 0) for node, data in nodes_data.items()
                        if node in community_nodes and 'pressure' in data}
            scope = f"(Community: {community_name})"
        else:
            pressures = {node: data.get('pressure', 0) for node, data in nodes_data.items()
                        if 'pressure' in data}
            scope = "(Entire Network)"
        if not pressures:
            print("No pressure data available")
            return None
        pressure_values = list(pressures.values())
        pressure_stats = {
            'scope': scope,
            'time_step': time_step,
            'total_nodes': len(pressures),
            'mean_pressure': float(np.mean(pressure_values)),
            'std_pressure': float(np.std(pressure_values)),
            'min_pressure': float(np.min(pressure_values)),
            'max_pressure': float(np.max(pressure_values)),
            'median_pressure': float(np.median(pressure_values)),
            'threshold': threshold,
            'nodes_below_threshold': {},
            'nodes_above_threshold': {}
        }
        for node, pressure in pressures.items():
            if pressure < threshold:
                pressure_stats['nodes_below_threshold'][node] = float(pressure)
            else:
                pressure_stats['nodes_above_threshold'][node] = float(pressure)
        pressure_stats['count_below'] = len(pressure_stats['nodes_below_threshold'])
        pressure_stats['count_above'] = len(pressure_stats['nodes_above_threshold'])
        key = f'pressure_dist_{time_step}_{community_name}' if community_name else f'pressure_dist_{time_step}'
        self.analysis_results[key] = pressure_stats
        print(f"✓ Mean Pressure: {pressure_stats['mean_pressure']:.2f} psi {scope}")
        print(f" Min: {pressure_stats['min_pressure']:.2f} | Max: {pressure_stats['max_pressure']:.2f}")
        print(f" Below {threshold} psi: {pressure_stats['count_below']} nodes")
        return pressure_stats
    def analyze_flow_patterns(self, time_step=None, community_name=None):
        """Analyze flow patterns in the network"""
        print(f"\n[Analysis Layer] Analyzing flow patterns...")
        if not self.data_layer.data['report']:
            print("Report must be loaded first")
            return None
        report = self.data_layer.data['report']
        times = list(report['results']['links'].keys())
        if not times:
            print("No link data in report")
            return None
        if time_step is None:
            time_step = times[0]
        elif time_step not in report['results']['links']:
            print(f"Time step {time_step} not found")
            return None
        links_data = report['results']['links'][time_step]
        if community_name:
            community_pipes = self._get_community_pipes(community_name)
            if not community_pipes:
                return None
            flows = [data.get('flow', 0) for link_id, data in links_data.items()
                    if link_id in community_pipes and 'flow' in data]
            velocities = [data.get('velocity', 0) for link_id, data in links_data.items()
                         if link_id in community_pipes and 'velocity' in data]
            scope = f"(Community: {community_name})"
        else:
            flows = [data.get('flow', 0) for data in links_data.values() if 'flow' in data]
            velocities = [data.get('velocity', 0) for data in links_data.values() if 'velocity' in data]
            scope = "(Entire Network)"
        if not flows:
            print("✗ No flow data available")
            return None
        flow_stats = {
            'scope': scope,
            'time_step': time_step,
            'total_links': len(flows),
            'mean_flow': float(np.mean(flows)),
            'std_flow': float(np.std(flows)),
            'min_flow': float(np.min(flows)),
            'max_flow': float(np.max(flows)),
            'total_flow': float(np.sum([abs(f) for f in flows])),
            'mean_velocity': float(np.mean(velocities)) if velocities else None,
            'max_velocity': float(np.max(velocities)) if velocities else None,
            'flow_directions': {
                'positive': int(sum(1 for f in flows if f > 0)),
                'negative': int(sum(1 for f in flows if f < 0)),
                'zero': int(sum(1 for f in flows if f == 0))
            }
        }
        key = f'flow_patterns_{time_step}_{community_name}' if community_name else f'flow_patterns_{time_step}'
        self.analysis_results[key] = flow_stats
        print(f"✓ Mean Flow: {flow_stats['mean_flow']:.2f} GPM {scope}")
        print(f" Total Flow: {flow_stats['total_flow']:.2f} GPM")
        return flow_stats
    def detect_anomalies(self, time_step=None, threshold_std=2.0, community_name=None):
        """Detect outliers in pressure and flow using standard deviation"""
        print(f"\n[Analysis Layer] Detecting anomalies (threshold={threshold_std} standard deviations)...")
        if not self.data_layer.data['report']:
            print("Report must be loaded first")
            return None
        report = self.data_layer.data['report']
        times_nodes = list(report['results']['nodes'].keys())
        times_links = list(report['results']['links'].keys())
        if time_step is None:
            time_step = times_nodes[0] if times_nodes else None
        if community_name:
            community_nodes = self._get_community_nodes(community_name)
            community_pipes = self._get_community_pipes(community_name)
            scope = f"(Community: {community_name})"
        else:
            community_nodes = None
            community_pipes = None
            scope = "(Entire Network)"
        print(f"Scope: {scope}")
        anomalies = {
            'scope': scope,
            'time_step': time_step,
            'pressure_anomalies': [],
            'flow_anomalies': [],
            'velocity_anomalies': []
        }
        # Pressure anomalies
        if time_step and time_step in report['results']['nodes']:
            nodes_data = report['results']['nodes'][time_step]
            pressures = []
            for node_id, data in nodes_data.items():
                if 'pressure' in data:
                    if community_nodes is None or node_id in community_nodes:
                        pressures.append((node_id, data.get('pressure', 0)))
            if pressures:
                pressure_values = [p[1] for p in pressures]
                mean_p = np.mean(pressure_values)
                std_p = np.std(pressure_values)
                for node_id, pressure in pressures:
                    z_score = abs((pressure - mean_p) / std_p) if std_p > 0 else 0
                    if z_score > threshold_std:
                        anomalies['pressure_anomalies'].append({
                            'node_id': node_id,
                            'pressure': float(pressure),
                            'z_score': float(z_score),
                            'deviation': float(pressure - mean_p)
                        })
        # Flow anomalies
        if time_step and time_step in report['results']['links']:
            links_data = report['results']['links'][time_step]
            flows = []
            for link_id, data in links_data.items():
                if 'flow' in data:
                    if community_pipes is None or link_id in community_pipes:
                        flows.append((link_id, data.get('flow', 0)))
            if flows:
                flow_values = [abs(f[1]) for f in flows]
                mean_f = np.mean(flow_values)
                std_f = np.std(flow_values)
                for link_id, flow in flows:
                    z_score = abs((abs(flow) - mean_f) / std_f) if std_f > 0 else 0
                    if z_score > threshold_std:
                        anomalies['flow_anomalies'].append({
                            'link_id': link_id,
                            'flow': float(flow),
                            'z_score': float(z_score)
                        })
        key = f'anomalies_{time_step}_{community_name}' if community_name else f'anomalies_{time_step}'
        self.analysis_results[key] = anomalies
        print(f"✓ Pressure Anomalies: {len(anomalies['pressure_anomalies'])}")
        print(f" Flow Anomalies: {len(anomalies['flow_anomalies'])}")
        return anomalies
    def compare_time_steps(self, time_step1=None, time_step2=None, community_name=None):
        """Compare results between two different time steps"""
        print(f"\n[Analysis Layer] Comparing time steps...")
        if not self.data_layer.data['report']:
            print("Report must be loaded first")
            return None
        report = self.data_layer.data['report']
        times = list(report['results']['nodes'].keys())
        if len(times) < 2:
            print("✗ Need at least 2 time steps for comparison")
            return None
        if time_step1 is None:
            time_step1 = times[0]
        if time_step2 is None:
            time_step2 = times[-1]
        if community_name:
            community_nodes = self._get_community_nodes(community_name)
            if not community_nodes:
                return None
            scope = f"(Community: {community_name})"
        else:
            community_nodes = None
            scope = "(Entire Network)"
        print(f"Scope: {scope}")
        comparison = {
            'scope': scope,
            'time_step1': time_step1,
            'time_step2': time_step2,
            'pressure_changes': {},
            'flow_changes': {},
            'summary': {}
        }
        # Compare pressure
        if time_step1 in report['results']['nodes'] and time_step2 in report['results']['nodes']:
            nodes1 = report['results']['nodes'][time_step1]
            nodes2 = report['results']['nodes'][time_step2]
            pressure_diffs = []
            for node_id in nodes1:
                if node_id in nodes2:
                    if community_nodes is None or node_id in community_nodes:
                        p1 = nodes1[node_id].get('pressure', 0)
                        p2 = nodes2[node_id].get('pressure', 0)
                        diff = p2 - p1
                        comparison['pressure_changes'][node_id] = {
                            'initial': float(p1),
                            'final': float(p2),
                            'change': float(diff),
                            'percent_change': float((diff / p1 * 100)) if p1 != 0 else 0.0
                        }
                        pressure_diffs.append(abs(diff))
            comparison['summary']['avg_pressure_change'] = float(np.mean(pressure_diffs)) if pressure_diffs else 0.0
            comparison['summary']['max_pressure_change'] = float(np.max(pressure_diffs)) if pressure_diffs else 0.0
        # Compare flow
        if time_step1 in report['results']['links'] and time_step2 in report['results']['links']:
            links1 = report['results']['links'][time_step1]
            links2 = report['results']['links'][time_step2]
            flow_diffs = []
            for link_id in links1:
                if link_id in links2:
                    f1 = links1[link_id].get('flow', 0)
                    f2 = links2[link_id].get('flow', 0)
                    diff = f2 - f1
                    comparison['flow_changes'][link_id] = {
                        'initial': float(f1),
                        'final': float(f2),
                        'change': float(diff)
                    }
                    flow_diffs.append(abs(diff))
            comparison['summary']['avg_flow_change'] = float(np.mean(flow_diffs)) if flow_diffs else 0.0
            comparison['summary']['max_flow_change'] = float(np.max(flow_diffs)) if flow_diffs else 0.0
        key = f'time_comparison_{community_name}' if community_name else 'time_comparison'
        self.analysis_results[key] = comparison
        print(f"✓ Avg Pressure Change: {comparison['summary'].get('avg_pressure_change', 0):.2f}")
        print(f" Avg Flow Change: {comparison['summary'].get('avg_flow_change', 0):.2f}")
        return comparison
    def save_analysis_results(self, output_path):
        """Save all analysis results to JSON file"""
        def convert_types(obj):
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {k: convert_types(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_types(item) for item in obj]
            else:
                return obj
        results_converted = convert_types(self.analysis_results)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results_converted, f, ensure_ascii=False, indent=4)
        print(f"\n✓ Analysis results saved to {output_path}")
    def generate_analysis_report(self, community_name=None):
        """Generate comprehensive analysis report"""
        report_lines = ["=" * 70]
        scope = f" - Community: {community_name}" if community_name else " - Full Network"
        report_lines.append(f"EPANET Network Analysis Report{scope}")
        report_lines.append("=" * 70)
        report_lines.append("")
        # Topology
        topo_key = f'topology_{community_name}' if community_name else 'topology'
        if topo_key in self.analysis_results:
            topo = self.analysis_results[topo_key]
            report_lines.append("## Network Topology")
            report_lines.append(f"Total Nodes: {topo['total_nodes']}")
            report_lines.append(f" - Junctions: {topo['junctions']}")
            report_lines.append(f" - Tanks: {topo['tanks']}")
            report_lines.append(f" - Reservoirs: {topo['reservoirs']}")
            report_lines.append(f"Total Links: {topo['total_links']}")
            report_lines.append(f" - Pipes: {topo['pipes']}")
            report_lines.append(f" - Pumps: {topo['pumps']}")
            report_lines.append(f" - Valves: {topo['valves']}")
            report_lines.append(f"Average Degree: {topo['average_degree']:.2f}")
            report_lines.append(f"Density: {topo['density']:.4f}")
            report_lines.append("")
        # Metrics
        metrics_key = f'metrics_{community_name}' if community_name else 'metrics'
        if metrics_key in self.analysis_results:
            metrics = self.analysis_results[metrics_key]
            report_lines.append("## Network Metrics")
            if metrics['diameter']:
                report_lines.append(f"Diameter: {metrics['diameter']}")
            if metrics['average_shortest_path']:
                report_lines.append(f"Avg Shortest Path: {metrics['average_shortest_path']:.2f}")
            if metrics.get('average_clustering'):
                report_lines.append(f"Avg Clustering: {metrics['average_clustering']:.4f}")
            report_lines.append("")
        report_lines.append("=" * 70)
        report_lines.append("End of Report")
        report_lines.append("=" * 70)
        full_report = "\n".join(report_lines)
        print(full_report)
        return full_report
# ============================================================
# Simulation Layer
# ============================================================
class SimulationLayer:
    """Simulation Layer - Responsible for hydraulic simulation and data extraction"""
    def __init__(self, inp_file: str):
        if not os.path.exists(inp_file):
            raise FileNotFoundError(f"File not found: {inp_file}")
        if not inp_file.lower().endswith('.inp'):
            raise ValueError("File must be .inp format")
        self.inp_file = inp_file
        self.d = None
        self.simulation_data = {
            'pos': {},
            'pressure': {},
            'velocity': {},
            'elevation': {},
            'diameters': {},
            'pump_curve_max_head': {},
            'valve_types_dict': {},
            'network_graph': None
        }
    def load_network(self):
        """Load EPANET network"""
        print("\n[Simulation Layer] Loading network with EPyT...")
        full_path = os.path.abspath(self.inp_file)
        self.d = epanet()
        try:
            self.d.loadEPANETFile(full_path)
            print("Network file loaded successfully!")
        except Exception as e:
            print(f"✗ Error loading file: {e}")
            raise
        node_count = self.d.getNodeCount()
        link_count = self.d.getLinkCount()
        print(f"Network: {node_count} nodes, {link_count} links")
        return self
    def run_simulation(self):
        """Run hydraulic simulation"""
        print("\n[Simulation Layer] Running hydraulic simulation...")
        try:
            self.d.openHydraulicAnalysis()
            self.d.initializeHydraulicAnalysis(0)
            tstep = 1
            while tstep > 0:
                self.d.runHydraulicAnalysis()
                tstep = self.d.nextHydraulicAnalysisStep()
            self.d.closeHydraulicAnalysis()
            print("✓ Simulation completed step-by-step")
        except Exception as e1:
            print(f"⚠ Step-by-step failed: {e1}")
            try:
                self.d.solveCompleteHydraulics()
                print("✓ Simulation completed using solveCompleteHydraulics")
            except Exception as e2:
                print(f"✗ Simulation failed: {e2}")
                raise
        return self
    def extract_coordinates(self):
        """Extract node coordinates"""
        print("\n[Simulation Layer] Extracting node coordinates...")
        node_count = self.d.getNodeCount()
        all_nodes = list(range(1, node_count + 1))
        coords = self.d.getNodeCoordinates()
        # Extract from EPyT
        if isinstance(coords, dict) and 'x' in coords and 'y' in coords:
            x_coords, y_coords = coords['x'], coords['y']
            for node_idx in all_nodes:
                try:
                    name = self.d.getNodeNameID(node_idx)
                    x, y = x_coords.get(node_idx, 0), y_coords.get(node_idx, 0)
                    if not (math.isnan(x) or math.isnan(y) or x == 0 or y == 0):
                        self.simulation_data['pos'][name] = (x, y)
                except:
                    continue
        else:
            for node_idx in all_nodes:
                try:
                    name = self.d.getNodeNameID(node_idx)
                    node_coords = self.d.getNodeCoordinates(node_idx)
                    if isinstance(node_coords, dict):
                        x, y = node_coords.get('x', 0), node_coords.get('y', 0)
                    elif len(node_coords) >= 2:
                        x, y = node_coords[0], node_coords[1]
                    else:
                        continue
                    if not (math.isnan(x) or math.isnan(y) or x == 0 or y == 0):
                        self.simulation_data['pos'][name] = (x, y)
                except:
                    continue
        # Read from .inp if failed
        if len(self.simulation_data['pos']) == 0:
            print("⚠ Warning: Reading coordinates from .inp file...")
            try:
                with open(self.inp_file, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                in_coords = False
                for line in lines:
                    line = line.strip()
                    if line.upper().startswith('[COORDINATES]'):
                        in_coords = True
                        continue
                    if in_coords and line.startswith('['):
                        break
                    if in_coords and line and not line.startswith(';'):
                        parts = line.split()
                        if len(parts) >= 3:
                            try:
                                name, x, y = parts[0], float(parts[1]), float(parts[2])
                                if not (x == 0 and y == 0):
                                    self.simulation_data['pos'][name] = (x, y)
                            except:
                                continue
            except Exception as e:
                print(f"✗ Error reading .inp: {e}")
        # Auto layout if no coordinates
        if len(self.simulation_data['pos']) < self.d.getNodeCount() * 0.3:
            print("⚠ Warning: Creating automatic layout...")
            G_temp = nx.Graph()
            link_nodes = np.array(self.d.getLinkNodesIndex())
            for i in range(self.d.getLinkCount()):
                try:
                    start_name = self.d.getNodeNameID(int(link_nodes[i, 0]))
                    end_name = self.d.getNodeNameID(int(link_nodes[i, 1]))
                    G_temp.add_edge(start_name, end_name)
                except:
                    continue
            self.simulation_data['pos'] = nx.spring_layout(G_temp, k=3, iterations=100, seed=42, scale=5000)
        if len(self.simulation_data['pos']) == 0:
            print("Failed to extract coordinates!")
        print(f"✓ Final: {len(self.simulation_data['pos'])} nodes with valid coordinates")
        return self
    def extract_hydraulic_data(self):
        """Extract hydraulic data (pressure, velocity, elevation, diameter)"""
        print("\n[Simulation Layer] Extracting hydraulic data...")
        junctions = list(self.d.getNodeJunctionIndex())
        all_links = list(range(1, self.d.getLinkCount() + 1))
        # Pressure
        try:
            values = self.d.getNodePressure()
            for i, idx in enumerate(junctions):
                name = self.d.getNodeNameID(idx)
                self.simulation_data['pressure'][name] = values[i] if i < len(values) else 0
        except:
            for idx in junctions:
                name = self.d.getNodeNameID(idx)
                try:
                    self.simulation_data['pressure'][name] = self.d.getNodePressure(idx)
                except:
                    self.simulation_data['pressure'][name] = 0
        # Velocity
        try:
            values = self.d.getLinkVelocity()
            for i, idx in enumerate(all_links):
                name = self.d.getLinkNameID(idx)
                self.simulation_data['velocity'][name] = abs(values[i]) if i < len(values) else 0
        except:
            for idx in all_links:
                name = self.d.getLinkNameID(idx)
                try:
                    self.simulation_data['velocity'][name] = abs(self.d.getLinkVelocity(idx))
                except:
                    self.simulation_data['velocity'][name] = 0
        # Elevation
        try:
            values = self.d.getNodeElevations()
            for i, idx in enumerate(range(1, self.d.getNodeCount() + 1)):
                name = self.d.getNodeNameID(idx)
                self.simulation_data['elevation'][name] = values[i] if i < len(values) else 0
        except:
            pass
        # Diameter
        try:
            values = self.d.getLinkDiameter()
            for i, idx in enumerate(all_links):
                name = self.d.getLinkNameID(idx)
                self.simulation_data['diameters'][name] = values[i] if i < len(values) else 0.3
        except:
            for idx in all_links:
                self.simulation_data['diameters'][self.d.getLinkNameID(idx)] = 0.3
        print("✓ Hydraulic data extracted")
        return self
    def extract_pump_curves(self):
        """Extract pump curves for maximum head"""
        print("\n[Simulation Layer] Extracting pump curves...")
        pumps = list(self.d.getLinkPumpIndex())
        for pump_idx in pumps:
            try:
                curve_id = self.d.getLinkPumpCurveID(pump_idx)
                if curve_id:
                    points = self.d.getCurveValue(curve_id)
                    if points and len(points) > 0:
                        max_head = max([p[1] for p in points])
                        self.simulation_data['pump_curve_max_head'][pump_idx] = f"{max_head:.0f}m"
                    else:
                        self.simulation_data['pump_curve_max_head'][pump_idx] = "N/A"
                else:
                    self.simulation_data['pump_curve_max_head'][pump_idx] = "N/A"
            except:
                self.simulation_data['pump_curve_max_head'][pump_idx] = "N/A"
        print(f"✓ Extracted {len(pumps)} pump curves")
        return self
    def extract_valve_types(self):
        """Extract valve types and colors"""
        print("\n[Simulation Layer] Extracting valve types...")
        valves = list(self.d.getLinkValveIndex())
        valve_type_map = {
            0: ('PRV', '#FF8C00'), 1: ('PSV', '#9932CC'), 2: ('PBV', '#8B0000'),
            3: ('FCV', '#00CED1'), 4: ('TCV', '#FF1493'), 5: ('GPV', '#D3D3D3')
        }
        if valves:
            try:
                types = self.d.getLinkValveType()
                for i, idx in enumerate(valves):
                    valve_id = self.d.getLinkNameID(idx)
                    valve_code = types[i] if i < len(types) else 5
                    valve_name, valve_color = valve_type_map.get(valve_code, ('GPV', '#D3D3D3'))
                    self.simulation_data['valve_types_dict'][valve_id] = (valve_name, valve_color)
            except:
                for idx in valves:
                    self.simulation_data['valve_types_dict'][self.d.getLinkNameID(idx)] = ('GPV', '#D3D3D3')
        print(f"✓ Extracted {len(valves)} valves")
        return self
    def build_network_graph(self):
        """Build network graph using NetworkX"""
        print("\n[Simulation Layer] Building network graph...")
        G = nx.Graph()
        # Add nodes
        for node in self.simulation_data['pos']:
            G.add_node(node, pos=self.simulation_data['pos'][node])
        # Add links
        link_nodes = np.array(self.d.getLinkNodesIndex())
        pumps = list(self.d.getLinkPumpIndex())
        valves = list(self.d.getLinkValveIndex())
        for i, link_idx in enumerate(range(1, self.d.getLinkCount() + 1)):
            try:
                link_name = self.d.getLinkNameID(link_idx)
                start_idx = int(link_nodes[i, 0])
                end_idx = int(link_nodes[i, 1])
                start_name = self.d.getNodeNameID(start_idx)
                end_name = self.d.getNodeNameID(end_idx)
                if start_name in self.simulation_data['pos'] and end_name in self.simulation_data['pos']:
                    diameter = self.simulation_data['diameters'].get(link_name, 0.3)
                    weight = 500 if link_idx in pumps else 300 if link_idx in valves else max(1.0, diameter * 1000)
                    G.add_edge(start_name, end_name, weight=weight, link_name=link_name, link_idx=link_idx)
            except:
                continue
        self.simulation_data['network_graph'] = G
        print(f"✓ Network built: {G.number_of_nodes()} nodes, {G.number_of_edges()} links")
        return self
    def run_all(self):
        """Run all simulation steps"""
        self.load_network()
        self.run_simulation()
        self.extract_coordinates()
        self.extract_hydraulic_data()
        self.extract_pump_curves()
        self.extract_valve_types()
        self.build_network_graph()
        return self
    def get_simulation_data(self):
        """Get all simulation data"""
        return self.simulation_data
    def cleanup(self):
        """Cleanup resources"""
        if self.d:
            try:
                self.d.close()
                self.d.unload()
                print("\n[Simulation Layer] EPyT session closed and unloaded")
            except:
                pass
# ============================================================
# Visualization Layer
# ============================================================
class VisualizationLayer:
    """Visualization Layer - Responsible for network visualization"""
    def __init__(self, simulation_layer: SimulationLayer):
        self.sim = simulation_layer
        self.data = simulation_layer.get_simulation_data()
        self.communities = None
    def set_communities(self, communities):
        """Set detected communities from DataLayer"""
        self.communities = communities
        print(f"\n[Visualization Layer] Set {len(communities) if communities else 0} communities")
        return self
    def _draw_community_boundaries(self, ax):
        """Draw community boundaries with dashed lines"""
        if not self.communities:
            print("⚠ No communities to draw")
            return
        print("\n[Visualization Layer] Drawing community boundaries...")
        community_colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8',
                           '#F7DC6F', '#BB8FCE', '#85C1E2', '#F8B195', '#C06C84']
        for idx, community_dict in enumerate(self.communities):
            comm_id = list(community_dict.keys())[0]
            comm_data = list(community_dict.values())[0]
            # Collect all nodes in community
            all_nodes = []
            all_nodes.extend(comm_data.get('junctions', {}).keys())
            all_nodes.extend(comm_data.get('tanks', {}).keys())
            all_nodes.extend(comm_data.get('reservoirs', {}).keys())
            # Get coordinates
            points = []
            for node in all_nodes:
                if node in self.data['pos']:
                    points.append(self.data['pos'][node])
            if len(points) < 3:
                print(f"⚠ {comm_id}: Insufficient points ({len(points)})")
                continue
            try:
                # Calculate Convex Hull for boundaries
                points_array = np.array(points)
                hull = ConvexHull(points_array)
                # Create polygon for community
                hull_points = points_array[hull.vertices]
                # Add margin to polygon
                center = hull_points.mean(axis=0)
                expanded_points = center + 1.15 * (hull_points - center)
                # Draw polygon with dashed lines
                color = community_colors[idx % len(community_colors)]
                polygon = Polygon(expanded_points, fill=True, alpha=0.08,
                                facecolor=color, edgecolor=color,
                                linewidth=2.5, linestyle='--', zorder=1)
                ax.add_patch(polygon)
                # Add community label
                label_pos = center
                ax.text(label_pos[0], label_pos[1], comm_id.replace('community', 'C'),
                       fontsize=14, ha='center', va='center', fontweight='bold',
                       color=color, alpha=0.7, zorder=11,
                       bbox=dict(boxstyle='round,pad=0.4', facecolor='white',
                                alpha=0.6, edgecolor=color, linewidth=2))
                print(f"✓ {comm_id}: {len(points)} nodes")
            except Exception as e:
                print(f"⚠ Error drawing {comm_id}: {e}")
    def visualize(self, output_path: str = None, show_communities: bool = True, title: str = None):
       """Create complete network visualization"""
       print("\n[Visualization Layer] Creating visualization...")
      
       # Setup colors
       p_bounds = [0, 24, 29, 80, 100, 1e6]
       p_colors = ['navy', 'lightblue', 'limegreen', 'darkgreen', 'red']
       p_cmap = ListedColormap(p_colors)
       p_norm = BoundaryNorm(p_bounds, p_cmap.N)
      
       v_bounds = [0, 2, 6, 1e6]
       v_colors = ['navy', 'cyan', 'yellow', 'red']
       v_cmap = ListedColormap(v_colors)
       v_norm = BoundaryNorm(v_bounds, v_cmap.N)
      
       # Setup figure
       fig, ax = plt.subplots(figsize=(24, 18))
       ax.set_aspect('equal')
      
       # Draw community boundaries first (in background)
       if show_communities and self.communities:
           self._draw_community_boundaries(ax)
      
       # Draw elevation contours
       self._draw_elevation_contours(ax)
      
       # Draw nodes and links
       self._draw_junctions(ax, p_cmap, p_norm)
       self._draw_links(ax, v_cmap, v_norm)
       self._draw_tanks_reservoirs(ax)
      
       # Add colorbars
       self._add_colorbars(fig, ax, p_cmap, p_norm, v_cmap, v_norm)
      
       # Add legend
       self._add_legend(fig)
      
       # Finalize plot
       if title:
           plt.title(title, fontsize=20, weight='bold', color='dimgray', pad=20)
       self._finalize_plot(ax, fig)
      
       # Save image
       if output_path is None:
           output_path = self.sim.inp_file.replace('.inp', '_VISUALIZATION_WITH_COMMUNITIES.png')
       plt.savefig(output_path, dpi=600, bbox_inches='tight', facecolor='white', pad_inches=0.3)
       print(f"\n✓ Image saved: {output_path}")
       plt.close(fig)
       return output_path
    def _draw_elevation_contours(self, ax):
        """Draw elevation contours with filled background"""
        if len(self.data['elevation']) > 3:
            xs = [self.data['pos'][n][0] for n in self.data['pos'] if n in self.data['elevation']]
            ys = [self.data['pos'][n][1] for n in self.data['pos'] if n in self.data['elevation']]
            zs = [self.data['elevation'][n] for n in self.data['pos'] if n in self.data['elevation']]
           
            xs_arr, ys_arr, zs_arr = np.array(xs), np.array(ys), np.array(zs)
            valid = ~np.isnan(zs_arr)
           
            if np.sum(valid) >= 3:
                xi = np.linspace(xs_arr.min(), xs_arr.max(), 100)
                yi = np.linspace(ys_arr.min(), ys_arr.max(), 100)
                xi, yi = np.meshgrid(xi, yi)
               
                try:
                    zi = griddata((xs_arr[valid], ys_arr[valid]), zs_arr[valid], (xi, yi), method='cubic')
                    # Draw contour lines
                    ax.contour(xi, yi, zi, levels=12, colors='gray', alpha=0.3, linewidths=0.5)
                    # Fill contours with terrain colormap
                    ax.contourf(xi, yi, zi, levels=12, cmap='terrain', alpha=0.12)
                except:
                    # Fallback to linear interpolation
                    zi = griddata((xs_arr[valid], ys_arr[valid]), zs_arr[valid], (xi, yi), method='linear')
                    ax.contour(xi, yi, zi, levels=12, colors='gray', alpha=0.3, linewidths=0.5)
                    ax.contourf(xi, yi, zi, levels=12, cmap='terrain', alpha=0.12)
   
    def _draw_junctions(self, ax, p_cmap, p_norm):
        """Draw junctions (nodes) with pressure colors and labels"""
        G = self.data['network_graph']
        node_degrees = dict(G.degree())
       
        # Get all positions for overlap detection
        all_x = [self.data['pos'][n][0] for n in self.data['pos']]
        all_y = [self.data['pos'][n][1] for n in self.data['pos']]
       
        for node, pos in self.data['pos'].items():
            if node in self.data['pressure']:
                pressure = self.data['pressure'][node]
                # Handle invalid pressure values
                pressure = 0 if np.isnan(pressure) or np.isinf(pressure) else pressure
                pressure = max(0, min(pressure, 200)) # Clamp to valid range
               
                color = p_cmap(p_norm(pressure))
                ax.scatter(pos[0], pos[1], c=[color], s=45, zorder=6,
                          edgecolors='black', linewidth=0.7, alpha=0.9)
               
                # Add labels for nodes with degree > 1 (not leaf nodes)
                if node_degrees.get(node, 0) > 1:
                    x, y = pos
                    # Smart label positioning to avoid overlap
                    dx = 18 if not any(abs(xo - x) < 70 and xo > x for xo in all_x) else -18
                    dy = 18 if not any(abs(yo - y) < 70 and yo > y for yo in all_y) else -18
                    ha = 'left' if dx > 0 else 'right'
                    va = 'bottom' if dy > 0 else 'top'
                   
                    ax.text(x + dx, y + dy, node, fontsize=5.5, ha=ha, va=va, zorder=7,
                           bbox=dict(boxstyle='round,pad=0.15', facecolor='white',
                                    alpha=0.9, edgecolor='gray', linewidth=0.5))
   
    def _draw_links(self, ax, v_cmap, v_norm):
        """Draw links (edges) with velocity colors, including pumps and valves"""
        G = self.data['network_graph']
        node_degrees = dict(G.degree())
       
        for u, v, data in G.edges(data=True):
            if u in self.data['pos'] and v in self.data['pos']:
                pos_u = self.data['pos'][u]
                pos_v = self.data['pos'][v]
                link_name = data.get('link_name')
                link_idx = data.get('link_idx')
               
                x1, y1 = pos_u
                x2, y2 = pos_v
                midx, midy = (x1 + x2) / 2, (y1 + y2) / 2
               
                # Check if this is a leaf pipe (connected to node with degree 1)
                u_degree = node_degrees.get(u, 0)
                v_degree = node_degrees.get(v, 0)
                is_leaf_pipe = (u_degree == 1 or v_degree == 1)
               
                # Draw PUMPS
                if self._is_pump(link_idx):
                    # Draw pump line
                    ax.plot([x1, x2], [y1, y2], lw=2.0, color='green', alpha=0.9, zorder=4)
                   
                    # Draw arrow at 70% of the way
                    dx, dy = x2 - x1, y2 - y1
                    L = np.hypot(dx, dy)
                    if L > 0:
                        arrow_x = x1 + 0.7 * dx
                        arrow_y = y1 + 0.7 * dy
                        ax.annotate('', xy=(arrow_x, arrow_y),
                                   xytext=(x1 + 0.5 * dx, y1 + 0.5 * dy),
                                   arrowprops=dict(arrowstyle='->,head_length=1.2,head_width=0.8',
                                                 color='darkgreen', lw=2.5), zorder=5)
                   
                    # Draw pump circle
                    ax.plot(midx, midy, 'o', ms=8, mfc='limegreen',
                           mec='darkgreen', mew=1.8, zorder=8)
                   
                    # Add pump label with max head
                    max_head = self._get_pump_max_head(link_idx)
                    label_text = f"{link_name}\n{max_head}"
                    ax.text(midx, midy - 25, label_text, fontsize=5.5, ha='center',
                           color='darkgreen', fontweight='bold',
                           bbox=dict(boxstyle='round,pad=0.2', facecolor='lightgreen',
                                    alpha=0.9, edgecolor='none'), zorder=9)
               
                # Draw VALVES
                elif self._is_valve(link_idx):
                    valve_type, valve_color = self._get_valve_info(link_idx, link_name)
                    ax.plot([x1, x2], [y1, y2], lw=2.5, color='gray', alpha=0.8, zorder=3)
                    ax.plot(midx, midy, 'x', ms=14, mew=2.8, mfc=valve_color,
                           mec=valve_color, zorder=8)
                    ax.text(midx, midy + 20, link_name, fontsize=5.5, ha='center',
                           va='bottom', color='black', fontweight='bold',
                           bbox=dict(boxstyle='round,pad=0.2', facecolor='white',
                                    alpha=0.9, edgecolor=valve_color, linewidth=1.2), zorder=9)
               
                # Draw PIPES
                else:
                    velocity = self.data['velocity'].get(link_name, 0)
                    velocity = 0 if np.isnan(velocity) or np.isinf(velocity) else velocity
                    velocity = max(0, min(velocity, 10)) # Clamp to valid range
                   
                    color = v_cmap(v_norm(velocity))
                    diameter = self.data['diameters'].get(link_name, 0.3)
                   
                    # Calculate line width based on diameter
                    d_mm = diameter * 1000
                    lw = 0.9 if d_mm < 200 else (1.3 if d_mm < 400 else 1.8)
                   
                    ax.plot([x1, x2], [y1, y2], color=color, linewidth=lw,
                           alpha=0.9, zorder=2)
                   
                    # Add pipe label (skip for leaf pipes to reduce clutter)
                    if not is_leaf_pipe:
                        ax.text(midx, midy, link_name, fontsize=5.5, ha='center',
                               va='center', color='black',
                               bbox=dict(boxstyle='round,pad=0.12', facecolor='white',
                                        alpha=0.9, edgecolor='none'), zorder=6)
   
    def _draw_tanks_reservoirs(self, ax):
        """Draw tanks and reservoirs with special markers"""
        # Draw TANKS
        if 'tanks' in self.data and self.data['tanks']:
            for tank_info in self.data['tanks']:
                name = tank_info.get('name')
                if name and name in self.data['pos']:
                    x, y = self.data['pos'][name]
                    # Draw square marker
                    ax.plot(x, y, 's', ms=12, mec='black', mfc='chocolate', mew=2, zorder=10)
                   
                    # Add tank label with initial level if available
                    level = tank_info.get('initial_level', np.nan)
                    text = f'{name}\n{level:.0f}m' if not np.isnan(level) else name
                    ax.text(x, y - 22, text, fontsize=5.5, ha='center', fontweight='bold',
                           bbox=dict(boxstyle='round,pad=0.25', facecolor='wheat',
                                    alpha=0.9, edgecolor='none'), zorder=10)
       
        # Draw RESERVOIRS
        if 'reservoirs' in self.data and self.data['reservoirs']:
            for reservoir_info in self.data['reservoirs']:
                name = reservoir_info.get('name')
                if name and name in self.data['pos']:
                    x, y = self.data['pos'][name]
                    # Draw H marker
                    ax.plot(x, y, 'H', ms=14, mec='black', mfc='navy', mew=2, zorder=10)
                    ax.text(x, y - 22, name, fontsize=5.5, ha='center', fontweight='bold',
                           bbox=dict(boxstyle='round,pad=0.25', facecolor='lightblue',
                                    alpha=0.9, edgecolor='none'), zorder=10)
   
    def _add_colorbars(self, fig, ax, p_cmap, p_norm, v_cmap, v_norm):
        """Add colorbars for pressure and velocity"""
        from matplotlib import cm
       
        # Prepare data for colorbars
        pressure_vals = []
        for node in self.data['pos']:
            if node in self.data['pressure']:
                p = self.data['pressure'][node]
                p = 0 if np.isnan(p) or np.isinf(p) else p
                pressure_vals.append(np.clip(p, 0, 200))
       
        velocity_vals = []
        for link_name in self.data['velocity']:
            v = self.data['velocity'][link_name]
            v = 0 if np.isnan(v) or np.isinf(v) else v
            velocity_vals.append(np.clip(v, 0, 10))
       
        # Pressure colorbar (left side)
        sm_p = cm.ScalarMappable(cmap=p_cmap, norm=p_norm)
        sm_p.set_array(pressure_vals)
        cbar_p = fig.colorbar(sm_p, ax=ax, fraction=0.03, pad=0.02,
                             location='left', ticks=[0, 24, 29, 80, 100], shrink=0.8)
        cbar_p.set_label('Pressure (psi)', fontsize=11, fontweight='bold')
        cbar_p.ax.tick_params(labelsize=9)
       
        # Velocity colorbar (right side)
        sm_v = cm.ScalarMappable(cmap=v_cmap, norm=v_norm)
        sm_v.set_array(velocity_vals)
        cbar_v = fig.colorbar(sm_v, ax=ax, fraction=0.03, pad=0.02,
                             location='right', ticks=[0, 2, 6], shrink=0.8)
        cbar_v.set_label('Velocity (fps)', fontsize=11, fontweight='bold')
        cbar_v.ax.tick_params(labelsize=9)
   
    def _add_legend(self, fig):
        """Add comprehensive legend in top-left corner"""
        legend_elements = [
            plt.Line2D([0], [0], color='gray', lw=2.5, label='Pipes'),
            plt.Line2D([0], [0], marker='>', ms=12, mfc='darkgreen', mec='darkgreen',
                       mew=2, label='Pumps', linestyle='None'),
            plt.Line2D([0], [0], marker='s', ms=11, mfc='chocolate', mec='black',
                       mew=2, label='Tanks', linestyle='None'),
            plt.Line2D([0], [0], marker='H', ms=13, mfc='navy', mec='black',
                       mew=2, label='Reservoirs', linestyle='None'),
        ]
       
        # Add valve types to legend
        valve_types = [
            ('PRV', '#FF8C00'), # Pressure Reducing Valve
            ('PSV', '#9932CC'), # Pressure Sustaining Valve
            ('PBV', '#8B0000'), # Pressure Breaker Valve
            ('FCV', '#00CED1'), # Flow Control Valve
            ('TCV', '#FF1493'), # Throttle Control Valve
            ('GPV', '#D3D3D3') # General Purpose Valve
        ]
       
        for label, color in valve_types:
            legend_elements.append(
                plt.Line2D([0], [0], marker='X', ms=13, mfc=color, mec=color,
                          mew=2.8, label=label, linestyle='None')
            )
       
        fig.legend(handles=legend_elements, loc='upper left',
                  bbox_to_anchor=(0.02, 0.98), ncol=2, fontsize=10,
                  frameon=True, fancybox=True, shadow=True,
                  title='Legend', title_fontsize=12,
                  facecolor='white', edgecolor='black')
   
    def _finalize_plot(self, ax, fig):
        """Finalize the plot with title, labels, and styling"""
        # Get network statistics
        node_count = len(self.data['pos'])
        valve_count = len([l for l in self.data.get('valves', [])])
       
        # Set title
        filename = os.path.basename(self.sim.inp_file) if hasattr(self.sim, 'inp_file') else 'Network'
        ax.set_title(f'{filename} | Nodes: {node_count} | Valves: {valve_count}',
                    fontsize=15, fontweight='bold', pad=25)
       
        # Set labels
        ax.set_xlabel('X Coordinate (m)', fontsize=13, fontweight='bold')
        ax.set_ylabel('Y Coordinate (m)', fontsize=13, fontweight='bold')
       
        # Grid and background
        ax.grid(True, alpha=0.15, linestyle='--', linewidth=0.5)
        ax.set_facecolor('#f8f9fa')
        fig.patch.set_facecolor('white')
       
        # Adjust layout
        plt.subplots_adjust(left=0.09, right=0.88, bottom=0.08, top=0.88)
   
    # Helper methods
    def _is_pump(self, link_idx):
        """Check if link is a pump"""
        return link_idx in self.data.get('pumps', [])
   
    def _is_valve(self, link_idx):
        """Check if link is a valve"""
        return link_idx in self.data.get('valves', [])
   
    def _get_pump_max_head(self, pump_idx):
        """Get maximum head from pump curve"""
        if 'pump_curves' in self.data and pump_idx in self.data['pump_curves']:
            return self.data['pump_curves'][pump_idx]
        return "N/A"
   
    def _get_valve_info(self, link_idx, link_name):
        """Get valve type and color"""
        valve_type_map = {
            0: ('PRV', '#FF8C00'),
            1: ('PSV', '#9932CC'),
            2: ('PBV', '#8B0000'),
            3: ('FCV', '#00CED1'),
            4: ('TCV', '#FF1493'),
            5: ('GPV', '#D3D3D3')
        }
       
        if 'valve_types' in self.data and link_name in self.data['valve_types']:
            valve_code = self.data['valve_types'][link_name]
            return valve_type_map.get(valve_code, ('GPV', '#D3D3D3'))
       
        return ('GPV', '#D3D3D3')
   
    def create_visualization(self, output_path: str = None, show_communities: bool = True, title: str = None):
        """
        إنشاء تصور للشبكة بدون تحليل.
       
        المعلمات:
        - output_path: مسار حفظ الصورة
        - show_communities: ما إذا كان سيتم عرض المجتمعات
       
        العائد:
        - img_path: مسار الصورة التي تم إنشاؤها
        """
        print("\n[إنشاء التصور] إنشاء تصور الشبكة...")
        img_path = self.visualize(output_path=output_path, show_communities=show_communities, title=title)
        print(f"✓ تم حفظ الصورة في: {img_path}")
        return img_path
 
    def visualize_and_analyze(self, prompt: str = "Analyze this EPANET water network visualization and explain key features like pressure distribution, flow patterns, and communities.", output_path: str = None, show_communities: bool = True, api_key: str = None):
        """
        دالة مجمعة: إنشاء التصور ثم تحليله.
        """
        # أولاً إنشاء الصورة
        img_path = self.create_visualization(output_path=output_path, show_communities=show_communities)
       
        # ثم تحليلها
        images_paths, ai_response = analyze_images(images=[img_path], prompt=prompt, api_key=api_key)
       
        return img_path, ai_response
 
# Note: The rest of the code (e.g., _draw_elevation_contours, etc.) had placeholders or incomplete parts in the original.
# They have been minimally implemented above for completeness. Adjust as needed.
def analyze_images(images, prompt="Analyze these images", api_key=None):
    """
    تحليل صورة واحدة أو أكثر باستخدام الذكاء الاصطناعي.
    المعلمات:
    - images: قائمة بمسارات الصور المراد تحليلها
    - prompt: النص المطلوب تحليله مع الصور
    - api_key: مفتاح API (اختياري)
    العائد:
    - (images_paths, ai_response) - قائمة بمسارات الصور ورد الذكاء الاصطناعي
    """
    if not images:
        return [], "Warning: No images provided"
    def encode_image(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    # Correct Gemini API payload structure
    parts = [{"text": prompt}]
    for p in images:
        parts.append({
            "inline_data": {
                "mime_type": "image/png",
                "data": encode_image(p)
            }
        })
    payload = {
        "contents": [{
            "parts": parts
        }]
    }
    api_key = api_key or "AIzaSyCW71TstPM0Tul8CeNODLRDyhZRQk94I_U"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
    headers = {"Content-Type": "application/json", "X-goog-api-key": api_key}
    try:
        response = requests.post(url, headers=headers, json=payload)
        data = response.json()
        # Check for errors first
        if "error" in data:
            return images, f"API Error: {data['error']['message']}"
        # Extract text from successful response
        if "candidates" in data and len(data["candidates"]) > 0:
            candidate = data["candidates"][0]
            if "content" in candidate and "parts" in candidate["content"]:
                text = candidate["content"]["parts"][0]["text"]
                return images, text
        return images, "Unexpected response format"
    except Exception as e:
        return images, f"An error occurred: {e}"