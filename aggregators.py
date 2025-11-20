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