"""High-level aggregator functions for EPANET analysis with registry support.

These functions wrap the smaller classes in `functions.py` (DataLayer,
AnalysisLayer, SimulationLayer, VisualizationLayer) to provide one-call
workflows. Updated to support independent folders, registry management,
and query functions for agents.
"""
from typing import Optional, Tuple, List, Dict, Any
import os
import json
import shutil
import re
from datetime import datetime
from pathlib import Path

from functions import DataLayer, AnalysisLayer, SimulationLayer, VisualizationLayer


def get_registry_path(project_dir: str = ".") -> str:
    """Get path to files_registry.json."""
    return os.path.join(project_dir, "registries", "files_registry.json")


def update_registry(registry_path: str, entry: Dict[str, Any], action: str = "add") -> bool:
    """Update the central registry with new entry or modifications."""
    try:
        if not os.path.exists(registry_path):
            os.makedirs(os.path.dirname(registry_path), exist_ok=True)
            with open(registry_path, "w") as f:
                json.dump({}, f, indent=2)
        
        with open(registry_path, "r") as f:
            registry = json.load(f)
        
        if action == "add":
            registry[entry["filename"]] = entry
        elif action == "update":
            if entry["filename"] in registry:
                registry[entry["filename"]].update(entry)
        
        registry["active_file"] = entry.get("filename", registry.get("active_file"))
        
        with open(registry_path, "w") as f:
            json.dump(registry, f, ensure_ascii=False, indent=2)
        
        print(f"[Registry] Updated: {entry['filename']}")
        return True
    except Exception as e:
        print(f"[Registry] Error updating: {e}")
        return False


def get_network_info(network_name: str, section: Optional[str] = None, component_id: Optional[str] = None, project_dir: str = ".") -> Dict[str, Any]:
    """Query network info from registry and underlying data."""
    registry_path = get_registry_path(project_dir)
    if not os.path.exists(registry_path):
        return {"error": "Registry not found"}
    
    with open(registry_path, "r") as f:
        registry = json.load(f)
    
    if network_name not in registry:
        return {"error": f"Network {network_name} not found in registry"}
    
    entry = registry[network_name]
    folder = entry["folder"]
    analysis_file = entry["analysis_file"]
    
    # Load analysis data
    with open(os.path.join(project_dir, analysis_file), "r") as f:
        analysis_data = json.load(f)
    
    info = {"network_name": network_name, "folder": folder}
    
    if section:
        if section in analysis_data:
            info["section_data"] = analysis_data[section]
        else:
            info["error"] = f"Section {section} not found"
        return info
    
    if component_id:
        # Search for component across sections
        for sec, data in analysis_data.items():
            if isinstance(data, dict) and component_id in data:
                info[f"{sec}_{component_id}"] = data[component_id]
        if not any(k.startswith(component_id) for k in info.keys() if k != "network_name"):
            info["error"] = f"Component {component_id} not found"
        return info
    
    # Full info
    info["analysis"] = analysis_data
    return info


def get_analysis_results(network_name: str, analysis_type: Optional[str] = None, details: Optional[str] = None, project_dir: str = ".") -> Dict[str, Any]:
    """Query specific analysis results from registry."""
    registry_path = get_registry_path(project_dir)
    if not os.path.exists(registry_path):
        return {"error": "Registry not found"}
    
    with open(registry_path, "r") as f:
        registry = json.load(f)
    
    if network_name not in registry:
        return {"error": f"Network {network_name} not found"}
    
    entry = registry[network_name]
    analysis_file = entry["analysis_file"]
    communities_file = entry["communities_file"]
    
    results = {"network_name": network_name}
    
    # Load analysis
    with open(os.path.join(project_dir, analysis_file), "r") as f:
        analysis_data = json.load(f)
    results["analysis"] = analysis_data
    
    if analysis_type:
        if analysis_type in analysis_data:
            results["specific_results"] = analysis_data[analysis_type]
        else:
            results["error"] = f"Analysis type {analysis_type} not found"
        if details:
            if isinstance(results["specific_results"], dict) and details in results["specific_results"]:
                results["details"] = results["specific_results"][details]
            else:
                results["error"] = f"Details {details} not found"
        return results
    
    # Load communities if needed
    if "communities" in analysis_type or not analysis_type:
        with open(os.path.join(project_dir, communities_file), "r") as f:
            communities_data = json.load(f)
        results["communities"] = communities_data
    
    return results


def get_modifications_from_registry(network_name: str, project_dir: str = ".") -> List[Dict[str, Any]]:
    """Get modifications for a network from registry."""
    registry_path = get_registry_path(project_dir)
    if not os.path.exists(registry_path):
        return []
    
    with open(registry_path, "r") as f:
        registry = json.load(f)
    
    if network_name not in registry:
        return []
    
    return registry[network_name].get("modifications", [])


def get_image_path(network_name: str, image_type: str = "visualization", project_dir: str = ".") -> str:
    """Get image path from registry."""
    registry_path = get_registry_path(project_dir)
    images_registry_path = os.path.join(project_dir, "registries", "images_registry.json")
    
    with open(registry_path, "r") as f:
        registry = json.load(f)
    
    if network_name not in registry:
        return ""
    
    entry = registry[network_name]
    folder = entry["folder"]
    
    if os.path.exists(images_registry_path):
        with open(images_registry_path, "r") as f:
            images_reg = json.load(f)
        if network_name in images_reg.get(image_type, {}):
            return os.path.join(project_dir, images_reg[image_type][network_name])
    
    # Fallback to default
    return os.path.join(project_dir, folder, f"{network_name}_visualization.png")


def analyze_network(inp_path: str, verbose: bool = True, output_dir: str = ".", method: str = 'betweenness', top_n: int = 10) -> dict:
    """Run a bundled network analysis and save results to JSON.

    Returns the AnalysisLayer.analysis_results dict.
    """
    if verbose:
        print(f"[جامع] بدء تحليل الشبكة من {inp_path}...")
    os.makedirs(output_dir, exist_ok=True)
    dl = DataLayer()
    temp_json = os.path.join(output_dir, "temp_network.json")
    dl.convert_inp_to_json(inp_path, temp_json)
    dl.parse_json_network(temp_json)
    dl.build_graph()
    if verbose:
        G = dl.data.get('graph')
        if G is not None:
            print(f"[جامع] الجراف مبني: {G.number_of_nodes()} عقدة، {G.number_of_edges()} رابط.")
    al = AnalysisLayer(dl)
    al.analyze_network_topology()
    al.calculate_network_metrics()
    al.identify_critical_nodes(top_n=top_n, method=method)
    output_json = os.path.join(output_dir, "network_analysis.json")
    try:
        al.save_analysis_results(output_json)
    except Exception:
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(al.analysis_results, f, ensure_ascii=False, indent=2)
    if verbose:
        print(f"[جامع] النتائج محفوظة في {output_json}")
        try:
            print(al.generate_analysis_report())
        except Exception:
            pass
    return al.analysis_results


def detect_and_analyze_communities(inp_path: str, method: str = 'louvain', community_name: Optional[str] = None, verbose: bool = True, output_dir: str = ".", top_n: int = 10, threshold: float = 20.0, threshold_std: float = 2.0) -> Tuple[list, dict, str, str]:
    """Detect communities and run per-community analyses.

    Returns (communities, analysis_results, report_text, output_json_path)
    """
    if verbose:
        print(f"[جامع] كشف وتحليل المجتمعات بطريقة {method}...")
    os.makedirs(output_dir, exist_ok=True)
    dl = DataLayer()
    temp_json = os.path.join(output_dir, "temp_network.json")
    dl.convert_inp_to_json(inp_path, temp_json)
    dl.parse_json_network(temp_json)
    dl.build_graph()
    communities = dl.detect_communities(method)
    al = AnalysisLayer(dl).set_communities(communities)

    if community_name:
        al.analyze_network_topology(community_name=community_name)
        al.calculate_network_metrics(community_name=community_name)
        al.identify_critical_nodes(top_n=top_n, method='betweenness', community_name=community_name)
        al.identify_critical_pipes(top_n=top_n, criteria='flow', community_name=community_name)
        al.analyze_pressure_distribution(threshold=threshold, community_name=community_name)
        al.analyze_flow_patterns(community_name=community_name)
        al.detect_anomalies(threshold_std=threshold_std, community_name=community_name)
    else:
        for comm in communities or []:
            c_name = list(comm.keys())[0]
            al.analyze_network_topology(community_name=c_name)
            al.calculate_network_metrics(community_name=c_name)
            al.identify_critical_nodes(top_n=top_n, method='betweenness', community_name=c_name)
            al.identify_critical_pipes(top_n=top_n, criteria='flow', community_name=c_name)
            al.analyze_pressure_distribution(threshold=threshold, community_name=c_name)
            al.analyze_flow_patterns(community_name=c_name)
            al.detect_anomalies(threshold_std=threshold_std, community_name=c_name)

    output_json = os.path.join(output_dir, "communities_analysis.json")
    try:
        al.save_analysis_results(output_json)
    except Exception:
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(al.analysis_results, f, ensure_ascii=False, indent=2)

    try:
        report = al.generate_analysis_report(community_name)
    except Exception:
        report = ""

    if verbose:
        if report:
            print(f"[جامع] التقرير:\n{report}")
        print(f"[جامع] النتائج محفوظة في {output_json}")

    return communities, al.analysis_results, report, output_json


def perform_network_edits(inp_path: str, modifications: list[dict], verbose: bool = True, 
                          project_dir: str = ".", parent_name: Optional[str] = None) -> dict:
    """Apply modifications and create independent folder with full analyses.

    Creates new folder, applies edits, runs analyses, generates image, updates registry.
    """
    import uuid
    from datetime import datetime
    
    # Generate unique edit ID
    edit_id = f"edit_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
    
    # Create project structure if needed
    registries_dir = os.path.join(project_dir, "registries")
    os.makedirs(registries_dir, exist_ok=True)
    
    # Create new folder
    base_name = Path(inp_path).stem
    new_folder = os.path.join(project_dir, f"{base_name}_{edit_id}")
    os.makedirs(new_folder, exist_ok=True)
    
    # Copy original if parent provided, else copy inp_path
    if parent_name:
        parent_entry = get_network_info(parent_name, project_dir=project_dir)
        parent_inp = os.path.join(project_dir, parent_entry["folder"], f"{parent_name}.inp")
        shutil.copy2(parent_inp, os.path.join(new_folder, f"{base_name}_{edit_id}.inp"))
    else:
        shutil.copy2(inp_path, os.path.join(new_folder, f"{base_name}_{edit_id}.inp"))
    
    new_inp_path = os.path.join(new_folder, f"{base_name}_{edit_id}.inp")
    
    if verbose:
        print(f"[Edits] Created folder: {new_folder}")
    
    # Apply modifications
    dl = DataLayer()
    dl.load_epanet_model(new_inp_path)  # Or use JSON fallback
    applied_mods = []
    for mod in modifications:
        mod_type = mod.get('type')
        mod_id = mod.get('id')
        attribute = mod.get('attribute')
        value = mod.get('value')
        old_value = None
        
        if mod_type == 'pipe':
            if hasattr(dl, 'set_pipe_attribute'):
                old_value = dl.data['network']['links'][mod_id].get(attribute)
                dl.set_pipe_attribute(mod_id, attribute, value)
        # Similar for node, pump, valve...
        
        applied_mods.append({
            "type": mod_type, "id": mod_id, "attribute": attribute,
            "old_value": old_value, "new_value": value
        })
    
    # Save modified INP
    dl.save_network_to_inp(new_inp_path)
    
    # Run full analyses
    analysis_json = os.path.join(new_folder, "analysis.json")
    communities_json = os.path.join(new_folder, "communities.json")
    
    # Network analysis
    analyze_network(new_inp_path, verbose=verbose, output_dir=new_folder)
    os.rename(os.path.join(new_folder, "network_analysis.json"), analysis_json)
    
    # Communities
    _, _, _, comm_path = detect_and_analyze_communities(new_inp_path, verbose=verbose, output_dir=new_folder)
    os.rename(comm_path, communities_json)
    
    # Visualization
    img_path = os.path.join(new_folder, "visualization.png")
    title = f"Edit {edit_id} - {len(applied_mods)} modifications"
    create_visualization_with_title(new_inp_path, title, img_path, verbose=verbose)
    
    # Update registry
    entry = {
        "filename": f"{base_name}_{edit_id}.inp",
        "folder": f"{base_name}_{edit_id}/",
        "analysis_file": f"{base_name}_{edit_id}/analysis.json",
        "communities_file": f"{base_name}_{edit_id}/communities.json",
        "image": f"{base_name}_{edit_id}/visualization.png",
        "created_at": datetime.now().isoformat(),
        "status": "modified",
        "parent": parent_name or base_name + ".inp",
        "modifications": applied_mods,
        "evaluation_status": "pending"
    }
    registry_path = get_registry_path(project_dir)
    update_registry(registry_path, entry)
    
    # Update images registry if exists
    images_reg_path = os.path.join(registries_dir, "images_registry.json")
    if os.path.exists(images_reg_path):
        with open(images_reg_path, "r") as f:
            images_reg = json.load(f)
        if "visualization" not in images_reg:
            images_reg["visualization"] = {}
        images_reg["visualization"][entry["filename"]] = entry["image"]
        with open(images_reg_path, "w") as f:
            json.dump(images_reg, f, indent=2)
    
    if verbose:
        print(f"[Edits] Complete: {new_inp_path}, Image: {img_path}")
    
    return {
        "modified_inp_path": new_inp_path,
        "edit_id": edit_id,
        "modifications_applied": applied_mods,
        "image_path": img_path,
        "registry_entry": entry
    }


def get_images_for_client(working_dir: str, client_type: str = "diagnostic") -> dict:
    """Get appropriate images for different client types from storage.
    
    Parameters:
    -----------
    working_dir : str
        Path to working directory containing images folder.
    client_type : str
        Type of client: 'diagnostic', 'solution', 'evaluator'
        
    Returns:
    --------
    dict: Contains image paths and metadata based on client type.
    """
    import os
    import glob
    
    images_dir = os.path.join(working_dir, "images")
    if not os.path.exists(images_dir):
        return {'error': 'Images directory not found'}
    
    # Get all visualization images sorted by modification time (newest first)
    image_pattern = os.path.join(images_dir, "*_visualization.*")
    images = glob.glob(image_pattern)
    images.sort(key=os.path.getmtime, reverse=True)
    
    result = {
        'all_images': images,
        'client_type': client_type,
        'images_provided': []
    }
    
    if client_type in ['diagnostic', 'solution']:
        # These clients get the most recent image
        if images:
            result['images_provided'] = [images[0]]
            result['current_image'] = images[0]
        else:
            result['error'] = 'No images available'
            
    elif client_type == 'evaluator':
        # Evaluator gets the last two images for comparison
        if len(images) >= 2:
            result['images_provided'] = images[:2]
            result['before_image'] = images[1]  # Second newest
            result['after_image'] = images[0]   # Newest
        elif len(images) == 1:
            result['images_provided'] = images
            result['single_image'] = images[0]
            result['warning'] = 'Only one image available for comparison'
        else:
            result['error'] = 'Not enough images for comparison'
    
    return result



def simulate_and_visualize(inp_path: str, show_communities: bool = True, verbose: bool = True, output_dir: str = ".", method: str = 'louvain') -> Tuple[str, dict, Optional[list]]:
    """Run simulation and create network visualization.
    
    Returns (image_path, simulation_data, communities)
    """
    if verbose:
        print(f"[جامع] بدء المحاكاة والتصور...")
    os.makedirs(output_dir, exist_ok=True)
    
    # Run simulation
    sl = SimulationLayer(inp_path)
    try:
        sl.run_all()
        
        # Create visualization layer
        vl = VisualizationLayer(sl)
    
        # Detect communities if needed
        communities = None
        if show_communities:
            dl = DataLayer()
            temp_json = os.path.join(output_dir, "temp.json")
            dl.convert_inp_to_json(inp_path, temp_json)
            dl.parse_json_network(temp_json)
            dl.build_graph()
            communities = dl.detect_communities(method)
            try:
                vl.set_communities(communities)
            except Exception:
                pass
            if verbose:
                print(f"[جامع] {len(communities) if communities else 0} مجتمع مكتشف.")
    
        # Create visualization using the method from VisualizationLayer
        img_path = vl.create_visualization(
            output_path=os.path.join(output_dir, "network_visualization.png"),
            show_communities=show_communities
        )
    
        if verbose:
            print(f"[جامع] الصورة محفوظة في: {img_path}")
    finally:
        sl.cleanup()
    return img_path, sl.get_simulation_data(), communities


def create_visualization_with_title(inp_path: str, title: str, output_path: str = None, 
                                   show_communities: bool = True, verbose: bool = True) -> str:
    """Create network visualization with a custom title.
    
    Parameters:
    -----------
    inp_path : str
        Path to EPANET INP file
    title : str
        Title to add to the visualization
    output_path : str, optional
        Custom output path for the image
    show_communities : bool
        Whether to show community boundaries
    verbose : bool
        Whether to print progress messages
        
    Returns:
    --------
    str: Path to the created image
    """
    if verbose:
        print(f"[Aggregator] Creating visualization with title: {title}")
    
    # Run simulation
    sl = SimulationLayer(inp_path)
    try:
        sl.run_all()
        
        # Create visualization layer
        vl = VisualizationLayer(sl)
    
        # Detect communities if needed
        communities = None
        if show_communities:
            dl = DataLayer()
            temp_json = os.path.join(os.path.dirname(output_path) if output_path else ".", "temp.json")
            dl.convert_inp_to_json(inp_path, temp_json)
            dl.parse_json_network(temp_json)
            dl.build_graph()
            communities = dl.detect_communities('louvain')
            try:
                vl.set_communities(communities)
            except Exception:
                pass
        
        # Create visualization with title
        if output_path is None:
            output_path = os.path.join(os.path.dirname(inp_path), "network_visualization.png")
        
        img_path = vl.create_visualization(
            output_path=output_path,
            show_communities=show_communities,
            title=title  # Pass title to visualization layer
        )
        
        if verbose:
            print(f"[Aggregator] Visualization with title saved to: {img_path}")
        
    finally:
        sl.cleanup()
    return img_path




def analyze_images_with_ai(images: list, prompt: str = "Analyze these images and provide insights.", verbose: bool = True, api_key: str = None) -> Tuple[list, str]:
    """Analyze one or more images using AI.
    
    Parameters:
    -----------
    images : list
        List of image file paths to analyze
    prompt : str
        Text prompt for AI analysis
    verbose : bool
        Whether to print progress messages
    api_key : str, optional
        API key for Gemini (uses default if not provided)
    
    Returns:
    --------
    Tuple[list, str]: (images_paths, ai_response)
    """
    if verbose:
        print(f"[جامع] تحليل {len(images)} صورة باستخدام الذكاء الاصطناعي...")
    
    # Import the standalone analyze_images function from functions.py
    from functions import analyze_images

    # Use the standalone analyze_images function
    images_paths, ai_response = analyze_images(
        images=images,
        prompt=prompt,
        api_key=api_key
    )

    if verbose:
        print(f"[جامع] التحليل اكتمل بنجاح")

    return images_paths, ai_response


def comprehensive_analysis_with_ai(inp_path: str, output_dir: str = ".", method: str = 'betweenness', top_n: int = 10, community_method: str = 'louvain', ai_prompt: str = "Analyze this EPANET water network visualization and explain key features like pressure distribution, flow patterns, and communities.", show_communities: bool = True, verbose: bool = True, api_key: str = None) -> dict:
    """Run comprehensive network analysis including AI insights.

    Performs complete network analysis, community detection, visualization,
    and AI-powered analysis in one integrated workflow.

    Parameters:
    -----------
    inp_path : str
        Path to EPANET INP file
    output_dir : str
        Directory for output files (default: current directory)
    method : str
        Centrality method for critical nodes: 'betweenness', 'degree',
        'closeness', or 'eigenvector' (default: 'betweenness')
    top_n : int
        Number of top critical nodes to identify (default: 10)
    community_method : str
        Community detection method: 'louvain', 'girvan', or 'label'
        (default: 'louvain')
    ai_prompt : str
        Analysis prompt for AI (default: general analysis prompt)
    show_communities : bool
        Whether to show community boundaries in visualization (default: True)
    verbose : bool
        Whether to print progress messages (default: True)
    api_key : str, optional
        Google Gemini API key. If not provided, uses default key

    Returns:
    --------
    dict: Comprehensive results including network analysis, communities,
          visualization, and AI insights
    """
    if verbose:
        print(f"[جامع] بدء التحليل الشامل مع الذكاء الاصطناعي...")

    os.makedirs(output_dir, exist_ok=True)

    # Step 1: Network Analysis
    network_results = analyze_network(
        inp_path=inp_path,
        verbose=verbose,
        output_dir=output_dir,
        method=method,
        top_n=top_n
    )

    # Step 2: Community Analysis
    communities, community_analysis, _, _ = detect_and_analyze_communities(
        inp_path=inp_path,
        method=community_method,
        verbose=verbose,
        output_dir=output_dir,
        top_n=top_n
    )

    # Step 3: Visualization and AI Analysis
    img_path, ai_response, final_report = visualize_analyze_with_ai(
        inp_path=inp_path,
        prompt=ai_prompt,
        show_communities=show_communities,
        verbose=verbose,
        output_dir=output_dir,
        method=community_method,
        api_key=api_key
    )

    # Combine all results
    comprehensive_results = {
        'network_analysis': network_results,
        'communities': communities,
        'community_analysis': community_analysis,
        'visualization': {
            'image_path': img_path,
            'ai_response': ai_response,
            'final_report': final_report
        },
        'summary': {
            'total_nodes': network_results.get('topology', {}).get('total_nodes', 0),
            'total_links': network_results.get('topology', {}).get('total_links', 0),
            'communities_detected': len(communities),
            'critical_nodes_identified': len(network_results.get('critical_nodes', {})),
            'ai_analysis_completed': bool(ai_response)
        }
    }

    # Save comprehensive results
    output_json = os.path.join(output_dir, "comprehensive_analysis.json")
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(comprehensive_results, f, ensure_ascii=False, indent=2)

    if verbose:
        print(f"[جامع] التحليل الشامل اكتمل وتم حفظ النتائج في {output_json}")

    return comprehensive_results

def comprehensive_analysis(
    inp_path: str,
    output_dir: str = ".",
    title: str = "Vision-First Baseline Analysis",
    show_communities: bool = True,
    method: str = 'betweenness',
    top_n: int = 10,
    community_method: str = 'louvain',
    verbose: bool = True
 ) -> dict:
    """
    One-call function that does everything needed for baseline:
    1. analyze_network()
    2. detect_and_analyze_communities()
    3. create_visualization_with_title()
    
    Returns a dictionary with all results + image path.
    """
    if verbose:
        print(f"[Aggregator] Starting comprehensive_analysis on {inp_path}")

    os.makedirs(output_dir, exist_ok=True)

    # Step 1: Full network analysis
    network_results = analyze_network(
        inp_path=inp_path,
        verbose=verbose,
        output_dir=output_dir,
        method=method,
        top_n=top_n
    )

    # Step 2: Community detection + analysis
    communities, community_analysis, _, _ = detect_and_analyze_communities(
        inp_path=inp_path,
        method=community_method,
        verbose=verbose,
        output_dir=output_dir,
        top_n=top_n
    )

    # Step 3: High-quality visualization with title
    image_path = create_visualization_with_title(
        inp_path=inp_path,
        title=title,
        output_path=os.path.join(output_dir, "visualization.png"),
        show_communities=show_communities,
        verbose=verbose
    )

    result = {
        "network_analysis": network_results,
        "communities": communities,
        "community_analysis": community_analysis,
        "visualization_path": image_path,
        "summary": {
            "total_nodes": network_results.get("topology", {}).get("total_nodes", 0),
            "total_links": network_results.get("topology", {}).get("total_links", 0),
            "communities_detected": len(communities),
            "image_generated": image_path
        }
    }

    if verbose:
        print(f"[Aggregator] comprehensive_analysis completed → {image_path}")

    return result


def parse_toon_modifications(toon_path: str, verbose: bool = True):
    """
    تحليل ملف التعديلات بصيغة TOON
    
    المعلمات:
    - toon_path: مسار ملف TOON
    - verbose: طباعة التفاصيل
    
    العائد:
    - قائمة التعديلات
    """
    if verbose:
        print(f"\n{'='*70}")
        print(f"قراءة ملف التعديلات: {toon_path}")
        print(f"{'='*70}")
    
    try:
        with open(toon_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        modifications = []
        
        # البحث عن نمط modifications[N]{...}:
        pattern = r'modifications\[(\d+)\]\{([^}]+)\}:\s*((?:.*\n?)*?)(?=modifications\[|\Z)'
        matches = re.finditer(pattern, content, re.MULTILINE)
        
        for match in matches:
            count = match.group(1)
            headers = [h.strip() for h in match.group(2).split(',')]
            lines = match.group(3).strip().split('\n')
            
            if verbose:
                print(f"\n✓ وجدت {count} تعديل(ات)")
                print(f"  الحقول: {', '.join(headers)}")
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#') or line.startswith('//'):
                    continue
                
                # تحليل السطر
                values = [v.strip() for v in line.split(',')]
                
                if len(values) >= len(headers):
                    mod_dict = {}
                    for i, header in enumerate(headers):
                        if i < len(values):
                            mod_dict[header] = values[i]
                    
                    # تحويل إلى الصيغة المطلوبة
                    modification = {
                        'type': mod_dict.get('type', '').lower(),
                        'id': mod_dict.get('id', ''),
                        'attributes': {
                            mod_dict.get('attribute', ''): mod_dict.get('new_value', '')
                        },
                        'old_value': mod_dict.get('old_value', ''),
                        'reason': mod_dict.get('reason', '')
                    }
                    
                    # تحويل القيم الرقمية
                    attr_name = mod_dict.get('attribute', '')
                    new_val = mod_dict.get('new_value', '')
                    
                    # محاولة تحويل إلى رقم
                    try:
                        if '.' in new_val:
                            modification['attributes'][attr_name] = float(new_val)
                        else:
                            modification['attributes'][attr_name] = int(new_val)
                    except ValueError:
                        modification['attributes'][attr_name] = new_val
                    
                    modifications.append(modification)
                    
                    if verbose:
                        print(f"  • {modification['type']} {modification['id']}: "
                              f"{attr_name} = {new_val} ({modification.get('reason', 'N/A')})")
        
        if verbose:
            print(f"\n✓ إجمالي التعديلات المحملة: {len(modifications)}")
            print(f"{'='*70}\n")
        
        return modifications
    
    except FileNotFoundError:
        print(f"✗ خطأ: الملف غير موجود: {toon_path}")
        return []
    except Exception as e:
        print(f"✗ خطأ في تحليل TOON: {e}")
        return []


def apply_toon_modifications(base_inp: str, modifications_toon_path: str, 
                             output_dir: str, verbose: bool = True):
    """
    تطبيق التعديلات من ملف TOON على ملف INP
    
    المعلمات:
    - base_inp: مسار ملف INP الأصلي
    - modifications_toon_path: مسار ملف التعديلات بصيغة TOON
    - output_dir: مجلد الإخراج للملف المعدل
    - verbose: طباعة التفاصيل
    
    العائد:
    - مسار الملف المعدل أو None في حالة الفشل
    """
    
    if verbose:
        print(f"\n{'='*70}")
        print(f"تطبيق تعديلات TOON")
        print(f"{'='*70}")
        print(f"ملف INP الأصلي: {base_inp}")
        print(f"ملف التعديلات: {modifications_toon_path}")
        print(f"مجلد الإخراج: {output_dir}")
    
    # التحقق من وجود الملفات
    if not os.path.exists(base_inp):
        print(f"✗ خطأ: ملف INP غير موجود: {base_inp}")
        return None
    
    if not os.path.exists(modifications_toon_path):
        print(f"✗ خطأ: ملف TOON غير موجود: {modifications_toon_path}")
        return None
    
    # إنشاء مجلد الإخراج
    os.makedirs(output_dir, exist_ok=True)
    
    # تحميل الشبكة
    data_layer = DataLayer()
    
    # تحويل INP إلى JSON
    base_name = os.path.splitext(os.path.basename(base_inp))[0]
    temp_json = os.path.join(output_dir, f"{base_name}_temp.json")
    
    try:
        data_layer.convert_inp_to_json(base_inp, temp_json)
    except Exception as e:
        print(f"✗ خطأ في تحويل INP إلى JSON: {e}")
        return None
    
    # تحليل ملف TOON
    modifications = parse_toon_modifications(modifications_toon_path, verbose)
    
    if not modifications:
        print("✗ لا توجد تعديلات للتطبيق")
        return None
    
    # تطبيق التعديلات
    results = {
        'successful': [],
        'failed': [],
        'summary': {
            'total': len(modifications),
            'success_count': 0,
            'failed_count': 0
        }
    }
    
    if verbose:
        print(f"\n{'='*70}")
        print(f"تطبيق {len(modifications)} تعديل")
        print(f"{'='*70}")
    
    for idx, modification in enumerate(modifications, 1):
        mod_type = modification.get('type', '').lower()
        mod_id = modification.get('id', '')
        mod_attributes = modification.get('attributes', {})
        
        if verbose:
            print(f"\n[{idx}/{len(modifications)}] {mod_type.upper()} {mod_id}")
        
        success = True
        errors = []
        
        # تطبيق التعديلات حسب النوع
        for attr, value in mod_attributes.items():
            if mod_type == 'pipe':
                if not data_layer.set_pipe_attribute(mod_id, attr, value):
                    success = False
                    errors.append(f"فشل في تعديل {attr}")
            
            elif mod_type in ['node', 'junction']:
                if not data_layer.set_node_attribute(mod_id, attr, value):
                    success = False
                    errors.append(f"فشل في تعديل {attr}")
            
            elif mod_type == 'pump':
                if not data_layer.set_pump_attribute(mod_id, attr, value):
                    success = False
                    errors.append(f"فشل في تعديل {attr}")
            
            elif mod_type == 'valve':
                if not data_layer.set_valve_attribute(mod_id, attr, value):
                    success = False
                    errors.append(f"فشل في تعديل {attr}")
            
            else:
                success = False
                errors.append(f"نوع غير مدعوم: {mod_type}")
        
        # تسجيل النتيجة
        if success:
            results['successful'].append(modification)
            results['summary']['success_count'] += 1
            if verbose:
                print(f"  ✓ نجح")
        else:
            results['failed'].append({'modification': modification, 'errors': errors})
            results['summary']['failed_count'] += 1
            if verbose:
                print(f"  ✗ فشل: {', '.join(errors)}")
    
    # حفظ الملف المعدل
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    modified_inp = os.path.join(output_dir, f"{base_name}_modified_{timestamp}.inp")
    
    try:
        data_layer.save_network_to_inp(modified_inp)
        
        if verbose:
            print(f"\n{'='*70}")
            print(f"ملخص التعديلات")
            print(f"{'='*70}")
            print(f"✓ الناجحة: {results['summary']['success_count']}/{results['summary']['total']}")
            print(f"✗ الفاشلة: {results['summary']['failed_count']}/{results['summary']['total']}")
            print(f"\n✓ تم حفظ الملف المعدل: {modified_inp}")
            print(f"{'='*70}\n")
        
        return modified_inp
    
    except Exception as e:
        print(f"✗ خطأ في حفظ الملف: {e}")
        return None


def full_analysis_with_toon(base_inp: str, modifications_toon_path: str, 
                            output_dir: str, verbose: bool = True):
    """
    دالة شاملة: تطبيق التعديلات + المحاكاة + التحليل + التصور
    
    المعلمات:
    - base_inp: مسار ملف INP الأصلي
    - modifications_toon_path: مسار ملف التعديلات بصيغة TOON
    - output_dir: مجلد الإخراج
    - verbose: طباعة التفاصيل
    
    العائد:
    - قاموس يحتوي على جميع النتائج
    """
    
    if verbose:
        print(f"\n{'#'*70}")
        print(f"# تحليل شامل للشبكة مع تعديلات TOON")
        print(f"{'#'*70}\n")
    
    # إنشاء مجلد الإخراج
    os.makedirs(output_dir, exist_ok=True)
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'base_inp': base_inp,
        'modifications_file': modifications_toon_path,
        'output_dir': output_dir,
        'modified_inp': None,
        'simulation': None,
        'analysis': None,
        'visualization': None,
        'success': False
    }
    
    # 1. تطبيق التعديلات
    if verbose:
        print("\n" + "="*70)
        print("المرحلة 1: تطبيق التعديلات")
        print("="*70)
    
    modified_inp = apply_toon_modifications(base_inp, modifications_toon_path, 
                                           output_dir, verbose)
    
    if not modified_inp:
        print("✗ فشل في تطبيق التعديلات")
        return results
    
    results['modified_inp'] = modified_inp
    
    # 2. تشغيل المحاكاة
    if verbose:
        print("\n" + "="*70)
        print("المرحلة 2: المحاكاة الهيدروليكية")
        print("="*70)
    
    try:
        sim_layer = SimulationLayer(modified_inp)
        sim_layer.run_all()
        results['simulation'] = {
            'status': 'success',
            'nodes_count': len(sim_layer.simulation_data['pos']),
            'pressure_data': len(sim_layer.simulation_data['pressure']),
            'velocity_data': len(sim_layer.simulation_data['velocity'])
        }
        if verbose:
            print(f"✓ المحاكاة مكتملة")
            print(f"  العقد: {results['simulation']['nodes_count']}")
    except Exception as e:
        print(f"✗ خطأ في المحاكاة: {e}")
        results['simulation'] = {'status': 'failed', 'error': str(e)}
        return results
    
    # 3. التحليل
    if verbose:
        print("\n" + "="*70)
        print("المرحلة 3: التحليل")
        print("="*70)
    
    try:
        # تحويل إلى JSON للتحليل
        base_name = os.path.splitext(os.path.basename(modified_inp))[0]
        analysis_json = os.path.join(output_dir, f"{base_name}_network.json")
        
        data_layer = DataLayer()
        data_layer.convert_inp_to_json(modified_inp, analysis_json)
        data_layer.build_graph()
        
        # إنشاء طبقة التحليل
        analysis_layer = AnalysisLayer(data_layer)
        
        # تحليل البنية
        topology = analysis_layer.analyze_network_topology()
        
        # حساب المقاييس
        metrics = analysis_layer.calculate_network_metrics()
        
        # تحديد العقد الحرجة
        critical_nodes = analysis_layer.identify_critical_nodes(top_n=10)
        
        # تحديد الأنابيب الحرجة
        critical_pipes = analysis_layer.identify_critical_pipes(top_n=10)
        
        # حفظ نتائج التحليل
        analysis_output = os.path.join(output_dir, f"{base_name}_analysis.json")
        analysis_layer.save_analysis_results(analysis_output)
        
        results['analysis'] = {
            'status': 'success',
            'topology': topology,
            'metrics_summary': {
                'diameter': metrics.get('diameter'),
                'avg_clustering': metrics.get('average_clustering')
            },
            'critical_nodes_count': len(critical_nodes) if critical_nodes else 0,
            'critical_pipes_count': len(critical_pipes) if critical_pipes else 0,
            'analysis_file': analysis_output
        }
        
        if verbose:
            print(f"✓ التحليل مكتمل")
            print(f"  العقد: {topology['total_nodes']}")
            print(f"  الروابط: {topology['total_links']}")
    
    except Exception as e:
        print(f"✗ خطأ في التحليل: {e}")
        results['analysis'] = {'status': 'failed', 'error': str(e)}
    
    # 4. التصور
    if verbose:
        print("\n" + "="*70)
        print("المرحلة 4: إنشاء التصور")
        print("="*70)
    
    try:
        vis_layer = VisualizationLayer(sim_layer)
        
        # إنشاء عنوان مخصص
        base_name = os.path.splitext(os.path.basename(base_inp))[0]
        title = f"Modified Network: {base_name}"
        
        # إنشاء الصورة
        image_path = os.path.join(output_dir, f"{base_name}_visualization.png")
        vis_layer.visualize(output_path=image_path, show_communities=False, title=title)
        
        results['visualization'] = {
            'status': 'success',
            'image_path': image_path
        }
        
        if verbose:
            print(f"✓ الصورة محفوظة: {image_path}")
    
    except Exception as e:
        print(f"✗ خطأ في التصور: {e}")
        results['visualization'] = {'status': 'failed', 'error': str(e)}
    
    finally:
        # تنظيف الموارد
        try:
            sim_layer.cleanup()
        except:
            pass
    
    # 5. حفظ النتائج النهائية
    results['success'] = (
        results['simulation'] and results['simulation']['status'] == 'success' and
        results['visualization'] and results['visualization']['status'] == 'success'
    )
    
    results_file = os.path.join(output_dir, 'analysis_results.json')
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=4)
    
    if verbose:
        print(f"\n{'#'*70}")
        print(f"# التحليل مكتمل")
        print(f"{'#'*70}")
        print(f"✓ الملف المعدل: {results['modified_inp']}")
        if results['visualization']['status'] == 'success':
            print(f"✓ الصورة: {results['visualization']['image_path']}")
        if results.get('analysis', {}).get('status') == 'success':
            print(f"✓ التحليل: {results['analysis']['analysis_file']}")
        print(f"✓ النتائج الكاملة: {results_file}")
        print(f"{'#'*70}\n")
    
    return results



def apply_solution_and_visualize(
    base_inp: str,
    modifications_toon_path: str,
    output_dir: str,
    title: str = "Modified Network – After Solution",
    verbose: bool = True
  ) -> dict:
    """
    ApplyEdits Skill backend function.
    Reads modifications from a TOON file and applies them → creates new network + visualization.
    """
    from .toon_parser import parse_toon_file  # دالة بسيطة لقراءة TOON (سنضيفها لاحقًا)

    if verbose:
        print(f"[ApplyEdits] Applying solution from {modifications_toon_path}")

    os.makedirs(output_dir, exist_ok=True)

    # 1. قراءة التعديلات من ملف TOON
    toon_data = parse_toon_file(modifications_toon_path)
    modifications = []
    for line in toon_data.get("modifications", []):
        parts = line.split(',')
        if len(parts) >= 5:
            modifications.append({
                "type": parts[0].strip(),
                "id": parts[1].strip(),
                "attribute": parts[2].strip(),
                "new_value": float(parts[4].strip()) if parts[4].strip().replace('.','').isdigit() else parts[4].strip()
            })

    # 2. نسخ الملف الأساسي إلى المجلد الجديد
    new_inp = os.path.join(output_dir, "network_modified.inp")
    shutil.copy2(base_inp, new_inp)

    # 3. تطبيق التعديلات باستخدام DataLayer
    dl = DataLayer()
    dl.load_epanet_model(new_inp)

    applied = []
    failed = []
    for mod in modifications:
        try:
            if mod["type"] == "pipe":
                old = dl.data['network']['links'][mod["id"]].get(mod["attribute"])
                dl.set_pipe_attribute(mod["id"], mod["attribute"], mod["new_value"])
                applied.append({**mod, "old_value": old})
            # أضف دعمًا لـ valve, pump, node إلخ حسب الحاجة
        except Exception as e:
            failed.append({**mod, "reason": str(e)})

    dl.save_network_to_inp(new_inp)

    # 4. تحليل شامل + صورة
    comprehensive_analysis(
        inp_path=new_inp,
        output_dir=output_dir,
        title=title,
        verbose=verbose
    )

    # 5. تحديث السجل
    entry = {
        "filename": "network_modified.inp",
        "folder": output_dir,
        "image": os.path.join(output_dir, "visualization.png"),
        "modifications": applied,
        "evaluation_status": "pending"
    }
    update_registry(get_registry_path(), entry)

    return {
        "modified_inp_path": new_inp,
        "new_visualization_path": os.path.join(output_dir, "visualization.png"),
        "successful_modifications": applied,
        "failed_modifications": failed
    }


def visualize_analyze_with_ai(inp_path: str, prompt: str = "Analyze this EPANET water network visualization and explain key features like pressure distribution, flow patterns, and communities.", show_communities: bool = True, verbose: bool = True, output_dir: str = ".", method: str = 'louvain', api_key: str = None) -> Tuple[str, str, str]:
    """Create network visualization and analyze it with AI.
    
    Parameters:
    -----------
    inp_path : str
        Path to EPANET INP file
    prompt : str
        Analysis prompt for AI
    show_communities : bool
        Whether to show community boundaries
    verbose : bool
        Whether to print progress messages
    output_dir : str
        Directory for output files
    method : str
        Community detection method
    api_key : str, optional
        API key for Gemini
    
    Returns:
    --------
    Tuple[str, str, str]: (image_path, ai_response, final_report)
    """
    if verbose:
        print(f"[جامع] التصور والتحليل الذكي...")
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Step 1: Run simulation and create visualization
    sl = SimulationLayer(inp_path)
    try:
        sl.run_all()
        vl = VisualizationLayer(sl)
        
        # Detect communities if needed
        communities = None
        if show_communities:
            dl = DataLayer()
            temp_json = os.path.join(output_dir, "temp.json")
            dl.convert_inp_to_json(inp_path, temp_json)
            dl.parse_json_network(temp_json)
            dl.build_graph()
            communities = dl.detect_communities(method)
            try:
                vl.set_communities(communities)
            except Exception:
                pass
            if verbose:
                print(f"[جامع] {len(communities) if communities else 0} مجتمع مكتشف.")
        
        # Create visualization
        img_path = vl.create_visualization(
            output_path=os.path.join(output_dir, "network_visualization.png"),
            show_communities=show_communities
        )
        
        if verbose:
            print(f"[جامع] الصورة محفوظة في: {img_path}")
        
        # Step 2: Analyze with AI
        from functions import analyze_images
        images_paths, ai_response = analyze_images(
            images=[img_path],
            prompt=prompt,
            api_key=api_key
        )
        
        # Create final report
        final_report = f"مسار الصورة: {img_path}\n\nرد الذكاء الاصطناعي:\n{ai_response}"
        
        if verbose:
            print(f"[جامع] التحليل الذكي اكتمل")
        
        return img_path, ai_response, final_report
    finally:
        sl.cleanup()