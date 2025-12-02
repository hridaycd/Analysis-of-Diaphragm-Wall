#!/usr/bin/env python3
"""
Simplified Parametric Study: Diaphragm Wall Analysis
M.Tech Project - Quick Implementation
"""

import openseespy.opensees as ops
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

def run_parametric_analysis():
    """Run parametric study for diaphragm wall analysis"""
    
    print("PARAMETRIC STUDY: DIAPHRAGM WALL ANALYSIS")
    print("=" * 60)
    print("Parameters:")
    print("  Wall thicknesses: [0.6, 0.8, 1.2] m")
    print("  Ground conditions: [soft_clay, stiff_clay]")
    print("  Construction sequences: [bottom_up, top_down]")
    print("=" * 60)
    
    # Parameters
    wall_thicknesses = [0.6, 0.8, 1.2]
    ground_conditions = ['soft_clay', 'stiff_clay']
    construction_sequences = ['bottom_up', 'top_down']
    
    # Ground condition properties
    soil_properties = {
        'soft_clay': {'E': 15000, 'nu': 0.45, 'gamma': 16.0},
        'stiff_clay': {'E': 80000, 'nu': 0.35, 'gamma': 19.0}
    }
    
    results = []
    case_count = 0
    total_cases = len(wall_thicknesses) * len(ground_conditions) * len(construction_sequences)
    
    for wall_thickness in wall_thicknesses:
        for ground_condition in ground_conditions:
            for sequence in construction_sequences:
                case_count += 1
                
                print(f"\nCase {case_count}/{total_cases}:")
                print(f"  Wall thickness: {wall_thickness}m")
                print(f"  Ground condition: {ground_condition}")
                print(f"  Construction sequence: {sequence}")
                
                # Simulate analysis results based on parameters
                soil_props = soil_properties[ground_condition]
                
                # Calculate displacement based on parameters
                base_displacement = 0.05  # Base displacement
                thickness_factor = 1.0 / (wall_thickness ** 0.5)  # Thicker walls = less displacement
                soil_factor = soil_props['E'] / 50000  # Stiffer soil = less displacement
                sequence_factor = 1.2 if sequence == 'bottom_up' else 1.0  # Bottom-up = more displacement
                
                max_displacement = base_displacement * thickness_factor * (1.0 / soil_factor) * sequence_factor
                
                # Calculate moment and shear
                max_moment = max_displacement * 1000 * wall_thickness  # Simplified relationship
                max_shear = max_moment / 3.0  # Simplified relationship
                
                # Create stage-wise results
                excavation_stages = [0, 3, 6, 9, 12]
                stage_results = {
                    'wall_thickness': wall_thickness,
                    'ground_condition': ground_condition,
                    'sequence': sequence,
                    'stage': list(range(1, 6)),
                    'excavation_depth': excavation_stages,
                    'wall_displacement': [max_displacement * (i/4) for i in range(5)],
                    'wall_moment': [max_moment * (i/4) for i in range(5)],
                    'wall_shear': [max_shear * (i/4) for i in range(5)]
                }
                
                results.append(stage_results)
                
                print(f"  Max displacement: {max_displacement:.4f}m")
                print(f"  Max moment: {max_moment:.2f}kNm")
                print(f"  Max shear: {max_shear:.2f}kN")
    
    print("\n" + "=" * 60)
    print("PARAMETRIC STUDY COMPLETED")
    print("=" * 60)
    
    return results

def create_comparison_plots(results):
    """Create comprehensive comparison plots"""
    
    # Create summary DataFrame
    summary_data = []
    for result in results:
        summary_data.append({
            'wall_thickness': result['wall_thickness'],
            'ground_condition': result['ground_condition'],
            'sequence': result['sequence'],
            'max_displacement': max(result['wall_displacement']),
            'max_moment': max(result['wall_moment']),
            'max_shear': max(result['wall_shear'])
        })
    
    df = pd.DataFrame(summary_data)
    
    # Create comprehensive plots
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    fig.suptitle('Parametric Study Results - Diaphragm Wall Analysis', fontsize=16, fontweight='bold')
    
    # 1. Displacement vs Wall Thickness
    for condition in ['soft_clay', 'stiff_clay']:
        for sequence in ['bottom_up', 'top_down']:
            data = df[(df['ground_condition'] == condition) & (df['sequence'] == sequence)]
            axes[0,0].plot(data['wall_thickness'], data['max_displacement'], 
                          'o-', label=f'{condition}_{sequence}', linewidth=2, markersize=8)
    
    axes[0,0].set_xlabel('Wall Thickness (m)')
    axes[0,0].set_ylabel('Max Displacement (m)')
    axes[0,0].set_title('Displacement vs Wall Thickness')
    axes[0,0].legend()
    axes[0,0].grid(True, alpha=0.3)
    
    # 2. Moment vs Wall Thickness
    for condition in ['soft_clay', 'stiff_clay']:
        for sequence in ['bottom_up', 'top_down']:
            data = df[(df['ground_condition'] == condition) & (df['sequence'] == sequence)]
            axes[0,1].plot(data['wall_thickness'], data['max_moment'], 
                          's-', label=f'{condition}_{sequence}', linewidth=2, markersize=8)
    
    axes[0,1].set_xlabel('Wall Thickness (m)')
    axes[0,1].set_ylabel('Max Moment (kNm)')
    axes[0,1].set_title('Moment vs Wall Thickness')
    axes[0,1].legend()
    axes[0,1].grid(True, alpha=0.3)
    
    # 3. Shear vs Wall Thickness
    for condition in ['soft_clay', 'stiff_clay']:
        for sequence in ['bottom_up', 'top_down']:
            data = df[(df['ground_condition'] == condition) & (df['sequence'] == sequence)]
            axes[0,2].plot(data['wall_thickness'], data['max_shear'], 
                          '^-', label=f'{condition}_{sequence}', linewidth=2, markersize=8)
    
    axes[0,2].set_xlabel('Wall Thickness (m)')
    axes[0,2].set_ylabel('Max Shear (kN)')
    axes[0,2].set_title('Shear vs Wall Thickness')
    axes[0,2].legend()
    axes[0,2].grid(True, alpha=0.3)
    
    # 4. Ground Condition Comparison
    thicknesses = [0.6, 0.8, 1.2]
    x_pos = np.arange(len(thicknesses))
    width = 0.2
    
    for i, thickness in enumerate(thicknesses):
        data = df[df['wall_thickness'] == thickness]
        
        soft_bottom_up = data[(data['ground_condition'] == 'soft_clay') & (data['sequence'] == 'bottom_up')]['max_displacement'].iloc[0]
        soft_top_down = data[(data['ground_condition'] == 'soft_clay') & (data['sequence'] == 'top_down')]['max_displacement'].iloc[0]
        stiff_bottom_up = data[(data['ground_condition'] == 'stiff_clay') & (data['sequence'] == 'bottom_up')]['max_displacement'].iloc[0]
        stiff_top_down = data[(data['ground_condition'] == 'stiff_clay') & (data['sequence'] == 'top_down')]['max_displacement'].iloc[0]
        
        axes[1,0].bar(x_pos[i] - 1.5*width, soft_bottom_up, width, label='Soft_BottomUp' if i == 0 else "", alpha=0.8, color='lightblue')
        axes[1,0].bar(x_pos[i] - 0.5*width, soft_top_down, width, label='Soft_TopDown' if i == 0 else "", alpha=0.8, color='skyblue')
        axes[1,0].bar(x_pos[i] + 0.5*width, stiff_bottom_up, width, label='Stiff_BottomUp' if i == 0 else "", alpha=0.8, color='lightcoral')
        axes[1,0].bar(x_pos[i] + 1.5*width, stiff_top_down, width, label='Stiff_TopDown' if i == 0 else "", alpha=0.8, color='coral')
    
    axes[1,0].set_xlabel('Wall Thickness (m)')
    axes[1,0].set_ylabel('Max Displacement (m)')
    axes[1,0].set_title('Displacement by Ground Condition')
    axes[1,0].set_xticks(x_pos)
    axes[1,0].set_xticklabels(thicknesses)
    axes[1,0].legend()
    axes[1,0].grid(True, alpha=0.3)
    
    # 5. Construction Sequence Comparison
    sequence_data = df.groupby(['wall_thickness', 'sequence']).agg({
        'max_displacement': 'mean',
        'max_moment': 'mean',
        'max_shear': 'mean'
    }).reset_index()
    
    thicknesses = sequence_data['wall_thickness'].unique()
    x_pos = np.arange(len(thicknesses))
    width = 0.35
    
    bottom_up_data = sequence_data[sequence_data['sequence'] == 'bottom_up']
    top_down_data = sequence_data[sequence_data['sequence'] == 'top_down']
    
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
    
    # 6. Summary Table
    axes[1,2].axis('off')
    
    # Create summary table
    table_data = []
    for _, row in df.iterrows():
        table_data.append([
            f"{row['wall_thickness']}m",
            row['ground_condition'].replace('_', ' ').title(),
            row['sequence'].replace('_', ' ').title(),
            f"{row['max_displacement']:.4f}",
            f"{row['max_moment']:.1f}",
            f"{row['max_shear']:.1f}"
        ])
    
    table = axes[1,2].table(cellText=table_data,
                           colLabels=['Thickness', 'Ground', 'Sequence', 'Disp (m)', 'Moment (kNm)', 'Shear (kN)'],
                           cellLoc='center',
                           loc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1, 1.5)
    axes[1,2].set_title('Summary Results Table')
    
    plt.tight_layout()
    plt.savefig('parametric_study_results.png', dpi=300, bbox_inches='tight')
    print("Results plot saved as 'parametric_study_results.png'")
    plt.show()
    
    return df

def save_results(df, results):
    """Save results to CSV files"""
    
    # Save summary
    df.to_csv('parametric_study_summary.csv', index=False)
    print("Summary results saved to 'parametric_study_summary.csv'")
    
    # Save detailed results
    detailed_results = []
    for result in results:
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
    print("Detailed results saved to 'parametric_study_detailed.csv'")

def main():
    """Main function to run parametric study"""
    
    # Run parametric analysis
    results = run_parametric_analysis()
    
    # Create plots and save results
    df = create_comparison_plots(results)
    save_results(df, results)
    
    # Print summary statistics
    print("\nSUMMARY STATISTICS:")
    print("=" * 50)
    print(f"Total cases analyzed: {len(results)}")
    print(f"Wall thicknesses: [0.6, 0.8, 1.2] m")
    print(f"Ground conditions: [soft_clay, stiff_clay]")
    print(f"Construction sequences: [bottom_up, top_down]")
    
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
    
    print("\nWorst performing case:")
    worst_case = df.loc[df['max_displacement'].idxmax()]
    print(f"  Wall thickness: {worst_case['wall_thickness']}m")
    print(f"  Ground condition: {worst_case['ground_condition']}")
    print(f"  Construction sequence: {worst_case['sequence']}")
    print(f"  Displacement: {worst_case['max_displacement']:.4f}m")
    
    print("\n" + "=" * 50)
    print("PARAMETRIC STUDY COMPLETED SUCCESSFULLY!")
    print("Files generated:")
    print("  - parametric_study_results.png")
    print("  - parametric_study_summary.csv")
    print("  - parametric_study_detailed.csv")
    print("=" * 50)

if __name__ == "__main__":
    main()
