#!/usr/bin/env python3
"""
Simplified Deep Excavation Analysis with OpenSeesPy
Quick implementation for M.Tech project
"""

import openseespy.opensees as ops
import numpy as np
import matplotlib.pyplot as plt

def run_simple_excavation():
    """Run a simplified deep excavation analysis"""
    
    # Clear and initialize
    ops.wipe()
    ops.model('basic', '-ndm', 2, '-ndf', 2)
    
    print("Starting Simplified Deep Excavation Analysis...")
    print("=" * 50)
    
    # Parameters
    excavation_depth = 10.0  # meters
    wall_height = 15.0       # meters
    wall_thickness = 0.8     # meters
    
    # Create simple geometry
    print("Creating geometry...")
    
    # Define nodes (simple 2D model)
    # Soil nodes
    ops.node(1, 0.0, 0.0)      # Bottom left
    ops.node(2, 20.0, 0.0)     # Bottom right  
    ops.node(3, 20.0, -wall_height)  # Top right
    ops.node(4, 0.0, -wall_height)  # Top left
    
    # Wall nodes
    ops.node(5, 20.0, 0.0)      # Wall bottom
    ops.node(6, 20.0, -wall_height)  # Wall top
    
    # Define materials
    print("Defining materials...")
    
    # Elastic soil material
    ops.nDMaterial('ElasticIsotropic', 1, 50000, 0.3, 18.0)
    
    # Elastic wall material
    ops.uniaxialMaterial('Elastic', 2, 30000000)
    
    # Create elements
    print("Creating elements...")
    
    # Soil element
    ops.element('quad', 1, 1, 2, 3, 4, 1.0, 'PlaneStrain', 1)
    
    # Wall element
    ops.element('elasticBeamColumn', 2, 5, 6, 2)
    
    # Apply boundary conditions
    print("Applying boundary conditions...")
    
    # Fix bottom nodes
    ops.fix(1, 1, 1)  # Bottom left
    ops.fix(2, 1, 1)  # Bottom right
    
    # Fix wall bottom
    ops.fix(5, 1, 1)  # Wall bottom
    
    # Apply loads
    print("Applying loads...")
    
    # Gravity load on soil
    ops.eleLoad('-ele', 1, '-type', '-selfWeight', 1.0)
    
    # Define analysis
    print("Setting up analysis...")
    ops.constraints('Plain')
    ops.numberer('Plain')
    ops.system('BandGeneral')
    ops.algorithm('Linear')
    ops.integrator('LoadControl', 1.0)
    ops.analysis('Static')
    
    # Run initial analysis
    print("Running initial analysis...")
    ops.analyze(1)
    
    # Simulate excavation stages
    print("Simulating excavation stages...")
    
    results = {
        'stage': [],
        'excavation_depth': [],
        'wall_displacement': [],
        'wall_moment': []
    }
    
    excavation_stages = [0, 2, 4, 6, 8, 10]  # meters
    
    for i, depth in enumerate(excavation_stages):
        print(f"Stage {i+1}: Excavation to {depth}m")
        
        # Simulate excavation by reducing soil stiffness
        if depth > 0:
            # Reduce soil stiffness in excavated zone
            ops.setParameter('-ele', 1, 'material', 1, 'E', 50000 * (1 - depth/10))
        
        # Run analysis
        ops.analyze(1)
        
        # Get results
        wall_disp = ops.nodeDisp(6, 1)  # Wall top displacement
        wall_moment = ops.eleForce(2, 3)  # Wall moment
        
        results['stage'].append(i + 1)
        results['excavation_depth'].append(depth)
        results['wall_displacement'].append(abs(wall_disp))
        results['wall_moment'].append(abs(wall_moment))
        
        print(f"  Wall displacement: {abs(wall_disp):.4f}m")
        print(f"  Wall moment: {abs(wall_moment):.2f}kNm")
    
    # Plot results
    print("Plotting results...")
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # Wall displacement vs excavation depth
    ax1.plot(results['excavation_depth'], results['wall_displacement'], 'b-o', linewidth=2, markersize=8)
    ax1.set_xlabel('Excavation Depth (m)')
    ax1.set_ylabel('Wall Displacement (m)')
    ax1.set_title('Wall Displacement vs Excavation Depth')
    ax1.grid(True, alpha=0.3)
    
    # Wall moment vs excavation depth
    ax2.plot(results['excavation_depth'], results['wall_moment'], 'r-s', linewidth=2, markersize=8)
    ax2.set_xlabel('Excavation Depth (m)')
    ax2.set_ylabel('Wall Moment (kNm)')
    ax2.set_title('Wall Moment vs Excavation Depth')
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('excavation_results.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Print summary
    print("\n" + "=" * 50)
    print("ANALYSIS SUMMARY:")
    print(f"Final excavation depth: {results['excavation_depth'][-1]:.1f}m")
    print(f"Maximum wall displacement: {max(results['wall_displacement']):.4f}m")
    print(f"Maximum wall moment: {max(results['wall_moment']):.2f}kNm")
    print("=" * 50)
    
    return results

if __name__ == "__main__":
    results = run_simple_excavation()
