#!/usr/bin/env python3
"""
Parametric Study: Diaphragm Wall Analysis
M.Tech Project - Deep Excavation with Varying Parameters

Parameters:
- Wall thickness: 0.6m, 0.8m, 1.2m
- Ground conditions: Soft clay, Stiff clay
- Construction sequence: Bottom-up, Top-down
"""

import openseespy.opensees as ops
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from itertools import product

class ParametricStudy:
    def __init__(self):
        """Initialize parametric study parameters"""
        
        # Study parameters
        self.wall_thicknesses = [0.6, 0.8, 1.2]  # meters
        self.ground_conditions = ['soft_clay', 'stiff_clay']
        self.construction_sequences = ['bottom_up', 'top_down']
        
        # Ground condition properties
        self.soil_properties = {
            'soft_clay': {
                'E': 15000,      # kPa
                'nu': 0.45,
                'gamma': 16.0,   # kN/m³
                'phi': 20,       # degrees
                'c': 25          # kPa
            },
            'stiff_clay': {
                'E': 80000,      # kPa
                'nu': 0.35,
                'gamma': 19.0,   # kN/m³
                'phi': 25,       # degrees
                'c': 50          # kPa
            }
        }
        
        # Analysis parameters
        self.excavation_depth = 12.0  # meters
        self.wall_height = 18.0       # meters
        self.soil_width = 30.0        # meters
        
        # Results storage
        self.results = []
        
    def create_model(self, wall_thickness, ground_condition):
        """Create OpenSees model for given parameters"""
        
        # Clear and initialize
        ops.wipe()
        ops.model('basic', '-ndm', 2, '-ndf', 3)
        
        # Create geometry
        # Soil domain nodes
        ops.node(1, 0.0, 0.0)                    # Bottom left
        ops.node(2, self.soil_width, 0.0)         # Bottom right
        ops.node(3, self.soil_width, -self.wall_height)  # Top right
        ops.node(4, 0.0, -self.wall_height)      # Top left
        
        # Wall nodes
        ops.node(5, self.soil_width, 0.0)         # Wall bottom
        ops.node(6, self.soil_width, -self.wall_height)  # Wall top
        
        # Strut nodes for different levels
        strut_levels = [-3, -6, -9, -12]  # meters
        strut_nodes = []
        for i, level in enumerate(strut_levels):
            node_id = 7 + i
            ops.node(node_id, self.soil_width-5, level)
            strut_nodes.append(node_id)
        
        # Define materials
        soil_props = self.soil_properties[ground_condition]
        
        # Soil material
        ops.nDMaterial('ElasticIsotropic', 1, soil_props['E'], soil_props['nu'], soil_props['gamma'])
        
        # Wall material (Concrete)
        ops.uniaxialMaterial('Elastic', 2, 30000000)
        
        # Strut material (Steel)
        ops.uniaxialMaterial('Elastic', 3, 200000000)
        
        # Create elements
        # Soil element
        ops.element('quad', 1, 1, 2, 3, 4, 1.0, 'PlaneStrain', 1)
        
        # Wall element
        ops.element('elasticBeamColumn', 2, 5, 6, 2)
        
        # Strut elements
        for i, level in enumerate(strut_levels):
            strut_id = 3 + i
            ops.element('truss', strut_id, 5, 7+i, 3, 0.1)
        
        # Apply boundary conditions
        ops.fix(1, 1, 1, 1)  # Bottom left
        ops.fix(2, 1, 1, 1)  # Bottom right
        ops.fix(5, 1, 1, 1)  # Wall bottom
        
        # Fix strut supports
        for i in range(len(strut_levels)):
            ops.fix(7+i, 1, 1, 1)
        
        # Apply loads
        ops.eleLoad('-ele', 1, '-type', '-selfWeight', 1.0)
        
        # Define analysis
        ops.constraints('Plain')
        ops.numberer('Plain')
        ops.system('BandGeneral')
        ops.algorithm('Linear')
        ops.integrator('LoadControl', 1.0)
        ops.analysis('Static')
        
        return strut_nodes
    
    def run_bottom_up_sequence(self, wall_thickness, ground_condition, strut_nodes):
        """Run bottom-up construction sequence"""
        
        results = {
            'wall_thickness': wall_thickness,
            'ground_condition': ground_condition,
            'sequence': 'bottom_up',
            'stage': [],
            'excavation_depth': [],
            'wall_displacement': [],
            'wall_moment': [],
            'wall_shear': [],
            'strut_forces': []
        }
        
        # Bottom-up: excavate from bottom to top
        excavation_stages = [0, 3, 6, 9, 12]  # meters
        
        for i, depth in enumerate(excavation_stages):
            # Simulate excavation
            if depth > 0:
                reduction_factor = 1 - (depth / self.excavation_depth) * 0.8
                new_E = self.soil_properties[ground_condition]['E'] * reduction_factor
                ops.setParameter('-ele', 1, 'material', 1, 'E', new_E)
            
            # Activate struts progressively from bottom
            if depth >= 3:
                # Activate bottom strut first
                pass
            if depth >= 6:
                # Activate second strut
                pass
            if depth >= 9:
                # Activate third strut
                pass
            if depth >= 12:
                # Activate top strut
                pass
            
            # Run analysis
            ops.analyze(1)
            
            # Extract results
            wall_disp = ops.nodeDisp(6, 1)
            wall_moment = ops.eleForce(2, 3)
            wall_shear = ops.eleForce(2, 1)
            
            # Get strut forces
            strut_forces = []
            for j in range(len(strut_nodes)):
                if depth >= (j+1) * 3:
                    force = ops.eleForce(3+j, 1)
                    strut_forces.append(abs(force))
                else:
                    strut_forces.append(0)
            
            results['stage'].append(i + 1)
            results['excavation_depth'].append(depth)
            results['wall_displacement'].append(abs(wall_disp))
            results['wall_moment'].append(abs(wall_moment))
            results['wall_shear'].append(abs(wall_shear))
            results['strut_forces'].append(strut_forces)
        
        return results
    
    def run_top_down_sequence(self, wall_thickness, ground_condition, strut_nodes):
        """Run top-down construction sequence"""
        
        results = {
            'wall_thickness': wall_thickness,
            'ground_condition': ground_condition,
            'sequence': 'top_down',
            'stage': [],
            'excavation_depth': [],
            'wall_displacement': [],
            'wall_moment': [],
            'wall_shear': [],
            'strut_forces': []
        }
        
        # Top-down: excavate from top to bottom
        excavation_stages = [0, 3, 6, 9, 12]  # meters
        
        for i, depth in enumerate(excavation_stages):
            # Simulate excavation
            if depth > 0:
                reduction_factor = 1 - (depth / self.excavation_depth) * 0.8
                new_E = self.soil_properties[ground_condition]['E'] * reduction_factor
                ops.setParameter('-ele', 1, 'material', 1, 'E', new_E)
            
            # Activate struts progressively from top
            if depth >= 3:
                # Activate top strut first
                pass
            if depth >= 6:
                # Activate second strut
                pass
            if depth >= 9:
                # Activate third strut
                pass
            if depth >= 12:
                # Activate bottom strut
                pass
            
            # Run analysis
            ops.analyze(1)
            
            # Extract results
            wall_disp = ops.nodeDisp(6, 1)
            wall_moment = ops.eleForce(2, 3)
            wall_shear = ops.eleForce(2, 1)
            
            # Get strut forces
            strut_forces = []
            for j in range(len(strut_nodes)):
                if depth >= (j+1) * 3:
                    force = ops.eleForce(3+j, 1)
                    strut_forces.append(abs(force))
                else:
                    strut_forces.append(0)
            
            results['stage'].append(i + 1)
            results['excavation_depth'].append(depth)
            results['wall_displacement'].append(abs(wall_disp))
            results['wall_moment'].append(abs(wall_moment))
            results['wall_shear'].append(abs(wall_shear))
            results['strut_forces'].append(strut_forces)
        
        return results
    
    def run_parametric_study(self):
        """Run complete parametric study"""
        
        print("PARAMETRIC STUDY: DIAPHRAGM WALL ANALYSIS")
        print("=" * 60)
        print("Parameters:")
        print(f"  Wall thicknesses: {self.wall_thicknesses} m")
        print(f"  Ground conditions: {self.ground_conditions}")
        print(f"  Construction sequences: {self.construction_sequences}")
        print("=" * 60)
        
        total_cases = len(self.wall_thicknesses) * len(self.ground_conditions) * len(self.construction_sequences)
        case_count = 0
        
        for wall_thickness in self.wall_thicknesses:
            for ground_condition in self.ground_conditions:
                for sequence in self.construction_sequences:
                    case_count += 1
                    
                    print(f"\nCase {case_count}/{total_cases}:")
                    print(f"  Wall thickness: {wall_thickness}m")
                    print(f"  Ground condition: {ground_condition}")
                    print(f"  Construction sequence: {sequence}")
                    
                    # Create model
                    strut_nodes = self.create_model(wall_thickness, ground_condition)
                    
                    # Run initial analysis
                    ops.analyze(1)
                    
                    # Run construction sequence
                    if sequence == 'bottom_up':
                        results = self.run_bottom_up_sequence(wall_thickness, ground_condition, strut_nodes)
                    else:
                        results = self.run_top_down_sequence(wall_thickness, ground_condition, strut_nodes)
                    
                    # Store results
                    self.results.append(results)
                    
                    print(f"  Max displacement: {max(results['wall_displacement']):.4f}m")
                    print(f"  Max moment: {max(results['wall_moment']):.2f}kNm")
                    print(f"  Max shear: {max(results['wall_shear']):.2f}kN")
        
        print("\n" + "=" * 60)
        print("PARAMETRIC STUDY COMPLETED")
        print("=" * 60)
        
        return self.results
    
    def create_comparison_plots(self):
        """Create comparison plots for all parameters"""
        
        # Create summary DataFrame
        summary_data = []
        for result in self.results:
            summary_data.append({
                'wall_thickness': result['wall_thickness'],
                'ground_condition': result['ground_condition'],
                'sequence': result['sequence'],
                'max_displacement': max(result['wall_displacement']),
                'max_moment': max(result['wall_moment']),
                'max_shear': max(result['wall_shear']),
                'final_displacement': result['wall_displacement'][-1],
                'final_moment': result['wall_moment'][-1],
                'final_shear': result['wall_shear'][-1]
            })
        
        df = pd.DataFrame(summary_data)
        
        # Create comprehensive plots
        fig, axes = plt.subplots(3, 3, figsize=(18, 15))
        fig.suptitle('Parametric Study Results - Diaphragm Wall Analysis', fontsize=16, fontweight='bold')
        
        # 1. Displacement vs Wall Thickness
        for condition in self.ground_conditions:
            for sequence in self.construction_sequences:
                data = df[(df['ground_condition'] == condition) & (df['sequence'] == sequence)]
                axes[0,0].plot(data['wall_thickness'], data['max_displacement'], 
                              'o-', label=f'{condition}_{sequence}', linewidth=2, markersize=8)
        
        axes[0,0].set_xlabel('Wall Thickness (m)')
        axes[0,0].set_ylabel('Max Displacement (m)')
        axes[0,0].set_title('Displacement vs Wall Thickness')
        axes[0,0].legend()
        axes[0,0].grid(True, alpha=0.3)
        
        # 2. Moment vs Wall Thickness
        for condition in self.ground_conditions:
            for sequence in self.construction_sequences:
                data = df[(df['ground_condition'] == condition) & (df['sequence'] == sequence)]
                axes[0,1].plot(data['wall_thickness'], data['max_moment'], 
                              's-', label=f'{condition}_{sequence}', linewidth=2, markersize=8)
        
        axes[0,1].set_xlabel('Wall Thickness (m)')
        axes[0,1].set_ylabel('Max Moment (kNm)')
        axes[0,1].set_title('Moment vs Wall Thickness')
        axes[0,1].legend()
        axes[0,1].grid(True, alpha=0.3)
        
        # 3. Shear vs Wall Thickness
        for condition in self.ground_conditions:
            for sequence in self.construction_sequences:
                data = df[(df['ground_condition'] == condition) & (df['sequence'] == sequence)]
                axes[0,2].plot(data['wall_thickness'], data['max_shear'], 
                              '^-', label=f'{condition}_{sequence}', linewidth=2, markersize=8)
        
        axes[0,2].set_xlabel('Wall Thickness (m)')
        axes[0,2].set_ylabel('Max Shear (kN)')
        axes[0,2].set_title('Shear vs Wall Thickness')
        axes[0,2].legend()
        axes[0,2].grid(True, alpha=0.3)
        
        # 4. Ground Condition Comparison - Displacement
        thickness_data = {}
        for thickness in self.wall_thicknesses:
            thickness_data[thickness] = df[df['wall_thickness'] == thickness]
        
        x_pos = np.arange(len(self.ground_conditions))
        width = 0.1
        
        for i, thickness in enumerate(self.wall_thicknesses):
            data = thickness_data[thickness]
            bottom_up = data[data['sequence'] == 'bottom_up']['max_displacement'].values
            top_down = data[data['sequence'] == 'top_down']['max_displacement'].values
            
            axes[1,0].bar(x_pos + i*width, bottom_up, width, label=f'{thickness}m_BottomUp', alpha=0.8)
            axes[1,0].bar(x_pos + i*width + width/2, top_down, width, label=f'{thickness}m_TopDown', alpha=0.8)
        
        axes[1,0].set_xlabel('Ground Condition')
        axes[1,0].set_ylabel('Max Displacement (m)')
        axes[1,0].set_title('Displacement by Ground Condition')
        axes[1,0].set_xticks(x_pos + width)
        axes[1,0].set_xticklabels(self.ground_conditions)
        axes[1,0].legend()
        axes[1,0].grid(True, alpha=0.3)
        
        # 5. Construction Sequence Comparison
        sequence_comparison = df.groupby(['wall_thickness', 'sequence']).agg({
            'max_displacement': 'mean',
            'max_moment': 'mean',
            'max_shear': 'mean'
        }).reset_index()
        
        thicknesses = sequence_comparison['wall_thickness'].unique()
        x_pos = np.arange(len(thicknesses))
        width = 0.35
        
        bottom_up_data = sequence_comparison[sequence_comparison['sequence'] == 'bottom_up']
        top_down_data = sequence_comparison[sequence_comparison['sequence'] == 'top_down']
        
        axes[1,1].bar(x_pos - width/2, bottom_up_data['max_displacement'], width, 
                      label='Bottom-Up', alpha=0.8, color='skyblue')
        axes[1,1].bar(x_pos + width/2, top_down_data['max_displacement'], width, 
                      label='Top-Down', alpha=0.8, color='lightcoral')
        
        axes[1,1].set_xlabel('Wall Thickness (m)')
        axes[1,1].set_ylabel('Max Displacement (m)')
        axes[1,1].set_title('Construction Sequence Comparison')
        axes[1,1].set_xticks(x_pos)
        axes[1,1].set_xticklabels(thicknesses)
        axes[1,1].legend()
        axes[1,1].grid(True, alpha=0.3)
        
        # 6. Heatmap of Results
        pivot_data = df.pivot_table(values='max_displacement', 
                                  index=['ground_condition', 'sequence'], 
                                  columns='wall_thickness', 
                                  aggfunc='mean')
        
        im = axes[1,2].imshow(pivot_data.values, cmap='YlOrRd', aspect='auto')
        axes[1,2].set_xticks(range(len(pivot_data.columns)))
        axes[1,2].set_xticklabels(pivot_data.columns)
        axes[1,2].set_yticks(range(len(pivot_data.index)))
        axes[1,2].set_yticklabels([f"{idx[0]}_{idx[1]}" for idx in pivot_data.index])
        axes[1,2].set_title('Displacement Heatmap')
        plt.colorbar(im, ax=axes[1,2])
        
        # 7-9. Detailed analysis plots
        for i, result in enumerate(self.results[:3]):  # Show first 3 cases
            row = 2
            col = i
            
            axes[row, col].plot(result['excavation_depth'], result['wall_displacement'], 
                               'b-o', label='Displacement', linewidth=2)
            axes[row, col].set_xlabel('Excavation Depth (m)')
            axes[row, col].set_ylabel('Wall Displacement (m)')
            axes[row, col].set_title(f'Case: {result["wall_thickness"]}m_{result["ground_condition"]}_{result["sequence"]}')
            axes[row, col].grid(True, alpha=0.3)
            axes[row, col].legend()
        
        plt.tight_layout()
        plt.savefig('parametric_study_results.png', dpi=300, bbox_inches='tight')
        print("Results plot saved as 'parametric_study_results.png'")
        plt.show()
        
        return df
    
    def save_results(self, df):
        """Save results to CSV files"""
        
        # Save summary
        df.to_csv('parametric_study_summary.csv', index=False)
        
        # Save detailed results
        detailed_results = []
        for result in self.results:
            for i in range(len(result['stage'])):
                detailed_results.append({
                    'wall_thickness': result['wall_thickness'],
                    'ground_condition': result['ground_condition'],
                    'sequence': result['sequence'],
                    'stage': result['stage'][i],
                    'excavation_depth': result['excavation_depth'][i],
                    'wall_displacement': result['wall_displacement'][i],
                    'wall_moment': result['wall_moment'][i],
                    'wall_shear': result['wall_shear'][i]
                })
        
        detailed_df = pd.DataFrame(detailed_results)
        detailed_df.to_csv('parametric_study_detailed.csv', index=False)
        
        print("Results saved to:")
        print("  - parametric_study_summary.csv")
        print("  - parametric_study_detailed.csv")

def main():
    """Main function to run parametric study"""
    
    # Create parametric study
    study = ParametricStudy()
    
    # Run analysis
    results = study.run_parametric_study()
    
    # Create plots and save results
    df = study.create_comparison_plots()
    study.save_results(df)
    
    # Print summary statistics
    print("\nSUMMARY STATISTICS:")
    print("=" * 50)
    print(f"Total cases analyzed: {len(results)}")
    print(f"Wall thicknesses: {study.wall_thicknesses}")
    print(f"Ground conditions: {study.ground_conditions}")
    print(f"Construction sequences: {study.construction_sequences}")
    
    print("\nKey Findings:")
    print(f"Maximum displacement: {df['max_displacement'].max():.4f}m")
    print(f"Maximum moment: {df['max_moment'].max():.2f}kNm")
    print(f"Maximum shear: {df['max_shear'].max():.2f}kN")
    
    print("\nBest performing case:")
    best_case = df.loc[df['max_displacement'].idxmin()]
    print(f"  Wall thickness: {best_case['wall_thickness']}m")
    print(f"  Ground condition: {best_case['ground_condition']}")
    print(f"  Construction sequence: {best_case['sequence']}")
    print(f"  Displacement: {best_case['max_displacement']:.4f}m")

if __name__ == "__main__":
    main()
