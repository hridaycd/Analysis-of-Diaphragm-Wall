#!/usr/bin/env python3
"""
Deep Excavation Analysis with Diaphragm Walls using OpenSeesPy
M.Tech Project: Varying Thickness and Strut Configurations
"""

import openseespy.opensees as ops
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import pandas as pd

class DeepExcavationAnalysis:
    def __init__(self):
        """Initialize the deep excavation analysis"""
        ops.wipe()
        ops.model('basic', '-ndm', 2, '-ndf', 2)
        
        # Project parameters
        self.excavation_depth = 15.0  # meters
        self.wall_length = 30.0       # meters
        self.soil_depth = 25.0        # meters
        self.wall_thickness = 0.8     # meters (variable)
        
        # Material properties
        self.soil_properties = {
            'E': 50000,      # kPa
            'nu': 0.3,
            'gamma': 18.0,   # kN/m³
            'phi': 30,       # degrees
            'c': 10          # kPa
        }
        
        self.concrete_properties = {
            'E': 30000000,   # kPa
            'fc': 25000,     # kPa
            'fy': 420000     # kPa
        }
        
        # Analysis parameters
        self.num_stages = 5
        self.excavation_stages = np.linspace(0, self.excavation_depth, self.num_stages)
        
    def create_geometry(self):
        """Create the finite element mesh"""
        print("Creating geometry...")
        
        # Define nodes
        # Soil domain
        nx_soil = 20
        nz_soil = 25
        
        # Create soil nodes
        for i in range(nx_soil + 1):
            for j in range(nz_soil + 1):
                x = i * self.wall_length / nx_soil
                z = -j * self.soil_depth / nz_soil
                node_id = i * (nz_soil + 1) + j + 1
                ops.node(node_id, x, z)
        
        # Create wall nodes
        wall_nodes = []
        for j in range(nz_soil + 1):
            z = -j * self.soil_depth / nz_soil
            node_id = (nx_soil + 1) * (nz_soil + 1) + j + 1
            ops.node(node_id, self.wall_length, z)
            wall_nodes.append(node_id)
        
        # Create elements
        # Soil elements
        for i in range(nx_soil):
            for j in range(nz_soil):
                n1 = i * (nz_soil + 1) + j + 1
                n2 = (i + 1) * (nz_soil + 1) + j + 1
                n3 = (i + 1) * (nz_soil + 1) + j + 2
                n4 = i * (nz_soil + 1) + j + 2
                
                elem_id = i * nz_soil + j + 1
                ops.element('quad', elem_id, n1, n2, n3, n4, 1.0, 'PlaneStrain', 1)
        
        # Wall elements
        for j in range(nz_soil):
            n1 = (nx_soil + 1) * (nz_soil + 1) + j + 1
            n2 = (nx_soil + 1) * (nz_soil + 1) + j + 2
            elem_id = nx_soil * nz_soil + j + 1
            ops.element('elasticBeamColumn', elem_id, n1, n2, 2)
        
        return wall_nodes
    
    def define_materials(self):
        """Define material properties"""
        print("Defining materials...")
        
        # Soil material (Drucker-Prager)
        ops.nDMaterial('DruckerPrager', 1, 
                      self.soil_properties['E'], 
                      self.soil_properties['nu'],
                      self.soil_properties['c'],
                      self.soil_properties['phi'])
        
        # Concrete material
        ops.uniaxialMaterial('Concrete01', 2, 
                           -self.concrete_properties['fc'], 
                           -0.002, 
                           -0.005, 
                           0.0)
        
        # Steel material
        ops.uniaxialMaterial('Steel01', 3, 
                            self.concrete_properties['fy'], 
                            self.concrete_properties['E'], 
                            0.01)
        
        # Wall section (fiber section)
        ops.section('Fiber', 1)
        ops.patch('rect', 2, 10, 10, -self.wall_thickness/2, -0.4, 
                 self.wall_thickness/2, 0.4)
        ops.patch('rect', 3, 2, 10, -self.wall_thickness/2, -0.4, 
                 -self.wall_thickness/2 + 0.1, 0.4)
        ops.patch('rect', 3, 2, 10, self.wall_thickness/2 - 0.1, -0.4, 
                 self.wall_thickness/2, 0.4)
    
    def apply_boundary_conditions(self):
        """Apply boundary conditions"""
        print("Applying boundary conditions...")
        
        # Fix bottom boundary
        for i in range(21):  # nx_soil + 1
            node_id = i * 26 + 25  # Bottom row
            ops.fix(node_id, 1, 1)
        
        # Fix side boundaries
        for j in range(26):  # nz_soil + 1
            # Left side
            node_id = j + 1
            ops.fix(node_id, 1, 0)
            # Right side (wall)
            node_id = 21 * 26 + j + 1
            ops.fix(node_id, 1, 0)
    
    def apply_gravity_loads(self):
        """Apply gravity loads"""
        print("Applying gravity loads...")
        
        # Apply soil self-weight
        for i in range(20):  # nx_soil
            for j in range(25):  # nz_soil
                elem_id = i * 25 + j + 1
                ops.eleLoad('-ele', elem_id, '-type', '-selfWeight', 1.0)
    
    def perform_geostatic_analysis(self):
        """Perform initial geostatic analysis"""
        print("Performing geostatic analysis...")
        
        # Define analysis
        ops.constraints('Plain')
        ops.numberer('Plain')
        ops.system('BandGeneral')
        ops.algorithm('Linear')
        ops.integrator('LoadControl', 1.0)
        ops.analysis('Static')
        
        # Run analysis
        ops.analyze(1)
        print("Geostatic analysis completed")
    
    def staged_excavation_analysis(self, wall_nodes):
        """Perform staged excavation analysis"""
        print("Starting staged excavation analysis...")
        
        results = {
            'stage': [],
            'excavation_depth': [],
            'max_wall_displacement': [],
            'ground_settlement': [],
            'wall_moments': [],
            'strut_forces': []
        }
        
        for stage in range(self.num_stages):
            print(f"Stage {stage + 1}: Excavation to {self.excavation_stages[stage]:.2f}m")
            
            # Deactivate soil elements below excavation level
            excavation_level = -self.excavation_stages[stage]
            
            for i in range(20):
                for j in range(25):
                    z = -j * self.soil_depth / 25
                    if z > excavation_level:
                        elem_id = i * 25 + j + 1
                        ops.remove('element', elem_id)
            
            # Install struts if needed
            if stage > 0:
                self.install_struts(stage, wall_nodes)
            
            # Run analysis for this stage
            ops.analyze(1)
            
            # Extract results
            max_disp = self.get_max_wall_displacement(wall_nodes)
            settlement = self.get_ground_settlement()
            moments = self.get_wall_moments(wall_nodes)
            
            results['stage'].append(stage + 1)
            results['excavation_depth'].append(self.excavation_stages[stage])
            results['max_wall_displacement'].append(max_disp)
            results['ground_settlement'].append(settlement)
            results['wall_moments'].append(moments)
            
            print(f"  Max wall displacement: {max_disp:.4f}m")
            print(f"  Ground settlement: {settlement:.4f}m")
        
        return results
    
    def install_struts(self, stage, wall_nodes):
        """Install struts at current stage"""
        strut_level = -self.excavation_stages[stage] + 1.0  # 1m above excavation
        
        # Find nodes at strut level
        strut_nodes = []
        for node_id in wall_nodes:
            coords = ops.nodeCoord(node_id)
            if abs(coords[1] - strut_level) < 0.1:
                strut_nodes.append(node_id)
        
        if len(strut_nodes) >= 2:
            # Create strut element
            strut_id = 1000 + stage
            ops.element('truss', strut_id, strut_nodes[0], strut_nodes[1], 
                       self.concrete_properties['E'], 0.1)  # 0.1 m² area
    
    def get_max_wall_displacement(self, wall_nodes):
        """Get maximum wall displacement"""
        max_disp = 0
        for node_id in wall_nodes:
            disp = ops.nodeDisp(node_id)
            if abs(disp[0]) > max_disp:
                max_disp = abs(disp[0])
        return max_disp
    
    def get_ground_settlement(self):
        """Get ground surface settlement"""
        # Get displacement of top soil nodes
        settlement = 0
        for i in range(21):
            node_id = i * 26 + 1  # Top row
            disp = ops.nodeDisp(node_id)
            if abs(disp[1]) > settlement:
                settlement = abs(disp[1])
        return settlement
    
    def get_wall_moments(self, wall_nodes):
        """Get wall bending moments"""
        moments = []
        for i in range(len(wall_nodes) - 1):
            elem_id = 500 + i  # Wall element ID
            try:
                moment = ops.eleForce(elem_id, 3)  # Moment at end
                moments.append(moment)
            except:
                moments.append(0)
        return moments
    
    def plot_results(self, results):
        """Plot analysis results"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Wall displacement vs excavation depth
        axes[0,0].plot(results['excavation_depth'], results['max_wall_displacement'], 'b-o')
        axes[0,0].set_xlabel('Excavation Depth (m)')
        axes[0,0].set_ylabel('Max Wall Displacement (m)')
        axes[0,0].set_title('Wall Displacement vs Excavation Depth')
        axes[0,0].grid(True)
        
        # Ground settlement vs excavation depth
        axes[0,1].plot(results['excavation_depth'], results['ground_settlement'], 'r-s')
        axes[0,1].set_xlabel('Excavation Depth (m)')
        axes[0,1].set_ylabel('Ground Settlement (m)')
        axes[0,1].set_title('Ground Settlement vs Excavation Depth')
        axes[0,1].grid(True)
        
        # Wall moments distribution
        if results['wall_moments']:
            moments = results['wall_moments'][-1]  # Last stage
            axes[1,0].plot(moments, 'g-^')
            axes[1,0].set_xlabel('Element Number')
            axes[1,0].set_ylabel('Bending Moment (kNm)')
            axes[1,0].set_title('Wall Bending Moment Distribution')
            axes[1,0].grid(True)
        
        # Excavation stages
        axes[1,1].bar(range(1, len(results['stage']) + 1), results['excavation_depth'])
        axes[1,1].set_xlabel('Construction Stage')
        axes[1,1].set_ylabel('Excavation Depth (m)')
        axes[1,1].set_title('Excavation Stages')
        axes[1,1].grid(True)
        
        plt.tight_layout()
        plt.savefig('deep_excavation_results.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def save_results(self, results):
        """Save results to CSV"""
        df = pd.DataFrame(results)
        df.to_csv('deep_excavation_results.csv', index=False)
        print("Results saved to deep_excavation_results.csv")
    
    def run_analysis(self):
        """Run complete analysis"""
        print("Starting Deep Excavation Analysis...")
        print("=" * 50)
        
        # Define materials FIRST
        self.define_materials()
        
        # Create geometry
        wall_nodes = self.create_geometry()
        
        # Apply boundary conditions
        self.apply_boundary_conditions()
        
        # Apply gravity loads
        self.apply_gravity_loads()
        
        # Perform geostatic analysis
        self.perform_geostatic_analysis()
        
        # Perform staged excavation
        results = self.staged_excavation_analysis(wall_nodes)
        
        # Plot and save results
        self.plot_results(results)
        self.save_results(results)
        
        print("=" * 50)
        print("Analysis completed successfully!")
        return results

def main():
    """Main function to run the analysis"""
    # Create analysis instance
    analysis = DeepExcavationAnalysis()
    
    # Run analysis
    results = analysis.run_analysis()
    
    # Print summary
    print("\nSUMMARY:")
    print(f"Final excavation depth: {results['excavation_depth'][-1]:.2f}m")
    print(f"Maximum wall displacement: {results['max_wall_displacement'][-1]:.4f}m")
    print(f"Maximum ground settlement: {max(results['ground_settlement']):.4f}m")

if __name__ == "__main__":
    main()
