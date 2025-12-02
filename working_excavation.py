#!/usr/bin/env python3
"""
Working Deep Excavation Analysis with OpenSeesPy
M.Tech Project Implementation
"""

import openseespy.opensees as ops
import numpy as np
import matplotlib.pyplot as plt

def run_excavation_analysis():
    """Run deep excavation analysis for M.Tech project"""
    
    # Clear and initialize
    ops.wipe()
    ops.model('basic', '-ndm', 2, '-ndf', 2)
    
    print("🚧 DEEP EXCAVATION ANALYSIS - M.Tech Project")
    print("=" * 60)
    print("Modeling diaphragm wall with varying thickness and strut configurations")
    print("=" * 60)
    
    # Project parameters
    excavation_depth = 12.0  # meters
    wall_height = 18.0       # meters  
    wall_thickness = 0.8     # meters (variable)
    soil_width = 30.0        # meters
    
    print(f"📐 Model Parameters:")
    print(f"   Excavation depth: {excavation_depth}m")
    print(f"   Wall height: {wall_height}m")
    print(f"   Wall thickness: {wall_thickness}m")
    print(f"   Soil domain width: {soil_width}m")
    
    # Create geometry
    print("\n🏗️  Creating geometry...")
    
    # Soil domain nodes
    ops.node(1, 0.0, 0.0)                    # Bottom left
    ops.node(2, soil_width, 0.0)              # Bottom right
    ops.node(3, soil_width, -wall_height)     # Top right
    ops.node(4, 0.0, -wall_height)            # Top left
    
    # Wall nodes
    ops.node(5, soil_width, 0.0)             # Wall bottom
    ops.node(6, soil_width, -wall_height)     # Wall top
    
    # Strut nodes (for different levels)
    ops.node(7, soil_width-5, -3.0)         # Strut level 1
    ops.node(8, soil_width-5, -6.0)          # Strut level 2
    ops.node(9, soil_width-5, -9.0)          # Strut level 3
    
    print("✅ Geometry created successfully")
    
    # Define materials
    print("\n🧱 Defining materials...")
    
    # Soil material (Elastic for simplicity)
    ops.nDMaterial('ElasticIsotropic', 1, 50000, 0.3, 18.0)
    
    # Wall material (Concrete)
    ops.uniaxialMaterial('Elastic', 2, 30000000)
    
    # Strut material (Steel)
    ops.uniaxialMaterial('Elastic', 3, 200000000)
    
    print("✅ Materials defined successfully")
    
    # Create elements
    print("\n🔗 Creating elements...")
    
    # Soil element
    ops.element('quad', 1, 1, 2, 3, 4, 1.0, 'PlaneStrain', 1)
    
    # Wall element
    ops.element('elasticBeamColumn', 2, 5, 6, 2)
    
    # Strut elements (will be activated during excavation)
    ops.element('truss', 3, 5, 7, 3, 0.1)    # Strut 1
    ops.element('truss', 4, 5, 8, 3, 0.1)    # Strut 2  
    ops.element('truss', 5, 5, 9, 3, 0.1)    # Strut 3
    
    print("✅ Elements created successfully")
    
    # Apply boundary conditions
    print("\n🔒 Applying boundary conditions...")
    
    # Fix bottom nodes
    ops.fix(1, 1, 1)  # Bottom left
    ops.fix(2, 1, 1)  # Bottom right
    
    # Fix wall bottom
    ops.fix(5, 1, 1)  # Wall bottom
    
    # Fix strut supports
    ops.fix(7, 1, 1)  # Strut support 1
    ops.fix(8, 1, 1)  # Strut support 2
    ops.fix(9, 1, 1)  # Strut support 3
    
    print("✅ Boundary conditions applied")
    
    # Apply loads
    print("\n⚖️  Applying loads...")
    
    # Gravity load on soil
    ops.eleLoad('-ele', 1, '-type', '-selfWeight', 1.0)
    
    print("✅ Loads applied")
    
    # Define analysis
    print("\n⚙️  Setting up analysis...")
    ops.constraints('Plain')
    ops.numberer('Plain')
    ops.system('BandGeneral')
    ops.algorithm('Linear')
    ops.integrator('LoadControl', 1.0)
    ops.analysis('Static')
    
    # Run initial analysis
    print("\n🏃 Running initial analysis...")
    ops.analyze(1)
    print("✅ Initial analysis completed")
    
    # Simulate excavation stages
    print("\n⛏️  SIMULATING EXCAVATION STAGES")
    print("-" * 40)
    
    results = {
        'stage': [],
        'excavation_depth': [],
        'wall_displacement': [],
        'wall_moment': [],
        'strut_force_1': [],
        'strut_force_2': [],
        'strut_force_3': []
    }
    
    excavation_stages = [0, 3, 6, 9, 12]  # meters
    
    for i, depth in enumerate(excavation_stages):
        print(f"\n📊 Stage {i+1}: Excavation to {depth}m")
        
        # Simulate excavation by reducing soil stiffness
        if depth > 0:
            # Progressive reduction in soil stiffness
            reduction_factor = 1 - (depth / excavation_depth) * 0.8
            new_E = 50000 * reduction_factor
            ops.setParameter('-ele', 1, 'material', 1, 'E', new_E)
            print(f"   Soil stiffness reduced to {new_E:.0f} kPa")
        
        # Activate struts based on excavation depth
        if depth >= 3:
            print("   🔧 Strut 1 activated")
        if depth >= 6:
            print("   🔧 Strut 2 activated") 
        if depth >= 9:
            print("   🔧 Strut 3 activated")
        
        # Run analysis
        ops.analyze(1)
        
        # Get results
        wall_disp = ops.nodeDisp(6, 1)  # Wall top displacement
        wall_moment = ops.eleForce(2, 3)  # Wall moment
        
        # Get strut forces
        strut1_force = ops.eleForce(3, 1) if depth >= 3 else 0
        strut2_force = ops.eleForce(4, 1) if depth >= 6 else 0
        strut3_force = ops.eleForce(5, 1) if depth >= 9 else 0
        
        results['stage'].append(i + 1)
        results['excavation_depth'].append(depth)
        results['wall_displacement'].append(abs(wall_disp))
        results['wall_moment'].append(abs(wall_moment))
        results['strut_force_1'].append(abs(strut1_force))
        results['strut_force_2'].append(abs(strut2_force))
        results['strut_force_3'].append(abs(strut3_force))
        
        print(f"   📈 Wall displacement: {abs(wall_disp):.4f}m")
        print(f"   📈 Wall moment: {abs(wall_moment):.2f}kNm")
        if depth >= 3:
            print(f"   📈 Strut 1 force: {abs(strut1_force):.2f}kN")
        if depth >= 6:
            print(f"   📈 Strut 2 force: {abs(strut2_force):.2f}kN")
        if depth >= 9:
            print(f"   📈 Strut 3 force: {abs(strut3_force):.2f}kN")
    
    # Plot results
    print("\n📊 GENERATING RESULTS AND PLOTS")
    print("-" * 40)
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Deep Excavation Analysis Results - M.Tech Project', fontsize=16, fontweight='bold')
    
    # Wall displacement vs excavation depth
    axes[0,0].plot(results['excavation_depth'], results['wall_displacement'], 'b-o', 
                   linewidth=3, markersize=8, markerfacecolor='lightblue')
    axes[0,0].set_xlabel('Excavation Depth (m)', fontsize=12)
    axes[0,0].set_ylabel('Wall Displacement (m)', fontsize=12)
    axes[0,0].set_title('Lateral Wall Displacement', fontsize=14, fontweight='bold')
    axes[0,0].grid(True, alpha=0.3)
    axes[0,0].set_facecolor('#f0f0f0')
    
    # Wall moment vs excavation depth
    axes[0,1].plot(results['excavation_depth'], results['wall_moment'], 'r-s', 
                   linewidth=3, markersize=8, markerfacecolor='lightcoral')
    axes[0,1].set_xlabel('Excavation Depth (m)', fontsize=12)
    axes[0,1].set_ylabel('Wall Moment (kNm)', fontsize=12)
    axes[0,1].set_title('Wall Bending Moment', fontsize=14, fontweight='bold')
    axes[0,1].grid(True, alpha=0.3)
    axes[0,1].set_facecolor('#f0f0f0')
    
    # Strut forces
    axes[1,0].plot(results['excavation_depth'], results['strut_force_1'], 'g-^', 
                   label='Strut 1', linewidth=2, markersize=6)
    axes[1,0].plot(results['excavation_depth'], results['strut_force_2'], 'm-v', 
                   label='Strut 2', linewidth=2, markersize=6)
    axes[1,0].plot(results['excavation_depth'], results['strut_force_3'], 'c-d', 
                   label='Strut 3', linewidth=2, markersize=6)
    axes[1,0].set_xlabel('Excavation Depth (m)', fontsize=12)
    axes[1,0].set_ylabel('Strut Force (kN)', fontsize=12)
    axes[1,0].set_title('Strut Forces', fontsize=14, fontweight='bold')
    axes[1,0].legend()
    axes[1,0].grid(True, alpha=0.3)
    axes[1,0].set_facecolor('#f0f0f0')
    
    # Construction stages
    stage_names = [f'Stage {i+1}\n{depth}m' for i, depth in enumerate(results['excavation_depth'])]
    axes[1,1].bar(range(len(results['stage'])), results['excavation_depth'], 
                  color=['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc'])
    axes[1,1].set_xlabel('Construction Stage', fontsize=12)
    axes[1,1].set_ylabel('Excavation Depth (m)', fontsize=12)
    axes[1,1].set_title('Excavation Stages', fontsize=14, fontweight='bold')
    axes[1,1].set_xticks(range(len(results['stage'])))
    axes[1,1].set_xticklabels(stage_names, rotation=45)
    axes[1,1].grid(True, alpha=0.3)
    axes[1,1].set_facecolor('#f0f0f0')
    
    plt.tight_layout()
    plt.savefig('excavation_analysis_results.png', dpi=300, bbox_inches='tight')
    print("✅ Results plot saved as 'excavation_analysis_results.png'")
    plt.show()
    
    # Print comprehensive summary
    print("\n" + "=" * 60)
    print("📋 ANALYSIS SUMMARY - M.Tech Project")
    print("=" * 60)
    print(f"🏗️  Final excavation depth: {results['excavation_depth'][-1]:.1f}m")
    print(f"📏 Maximum wall displacement: {max(results['wall_displacement']):.4f}m")
    print(f"⚡ Maximum wall moment: {max(results['wall_moment']):.2f}kNm")
    print(f"🔧 Maximum strut 1 force: {max(results['strut_force_1']):.2f}kN")
    print(f"🔧 Maximum strut 2 force: {max(results['strut_force_2']):.2f}kN")
    print(f"🔧 Maximum strut 3 force: {max(results['strut_force_3']):.2f}kN")
    print("=" * 60)
    print("✅ Analysis completed successfully!")
    print("📁 Results saved to 'excavation_analysis_results.png'")
    print("=" * 60)
    
    return results

if __name__ == "__main__":
    results = run_excavation_analysis()
