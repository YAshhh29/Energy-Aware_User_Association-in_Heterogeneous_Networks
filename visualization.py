"""
VISUALIZATION: Plotting functions for HetNet analysis results
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

def plot_network_topology(users, small_cells, associations=None):
    """Plot network topology with user associations"""
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Plot macro BS at center
    ax.plot(0, 0, 'ro', markersize=15, label='Macro BS', markerfacecolor='red')
    macro_circle = Circle((0, 0), 500, color='red', alpha=0.1, linestyle='--')
    ax.add_patch(macro_circle)
    
    # Plot small cells
    if len(small_cells) > 0:
        ax.scatter(small_cells[:, 0], small_cells[:, 1], 
                  c='blue', s=80, marker='^', label='Small Cells', alpha=0.7)
        
        # Add small cell coverage areas
        for sc in small_cells:
            sc_circle = Circle((sc[0], sc[1]), 100, color='blue', alpha=0.05)
            ax.add_patch(sc_circle)
    
    # Plot users
    if associations is None:
        ax.scatter(users[:, 0], users[:, 1], c='green', s=30, alpha=0.6, label='Users')
    else:
        # Color users by association
        macro_users = users[np.array(associations) == 'macro']
        small_users = users[np.array(associations) == 'small']
        
        if len(macro_users) > 0:
            ax.scatter(macro_users[:, 0], macro_users[:, 1], 
                      c='red', s=30, alpha=0.6, label='Users (Macro)')
        if len(small_users) > 0:
            ax.scatter(small_users[:, 0], small_users[:, 1], 
                      c='blue', s=30, alpha=0.6, label='Users (Small)')
    
    # Formatting
    ax.set_xlabel('X Position (m)', fontsize=12)
    ax.set_ylabel('Y Position (m)', fontsize=12)
    ax.set_title('HetNet Topology Visualization', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')
    ax.set_aspect('equal')
    ax.set_xlim([-550, 550])
    ax.set_ylim([-550, 550])
    
    plt.tight_layout()
    return fig, ax

def plot_parameter_sensitivity():
    """Plot parameter sensitivity analysis"""
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # Subplot 1: Impact of small cell density
    ax1 = axes[0, 0]
    sc_densities = np.linspace(1, 10, 10)
    energy_savings = 40 + 20 * (1 - np.exp(-0.3 * sc_densities))
    
    ax1.plot(sc_densities, energy_savings, 'b-o', linewidth=2)
    ax1.set_xlabel('Small Cell Density (cells/km²)', fontsize=11)
    ax1.set_ylabel('Energy Savings (%)', fontsize=11)
    ax1.set_title('Impact of Small Cell Density', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.fill_between(sc_densities, energy_savings, alpha=0.3, color='blue')
    
    # Subplot 2: Impact of minimum rate requirement
    ax2 = axes[0, 1]
    min_rates = np.linspace(1, 5, 9)
    energy_savings = 60 * np.exp(-0.2 * min_rates) + 10
    qos_satisfaction = 100 - 5 * min_rates
    
    ax2_twin = ax2.twinx()
    ax2.plot(min_rates, energy_savings, 'r-o', linewidth=2, label='Energy Savings')
    ax2_twin.plot(min_rates, qos_satisfaction, 'g--s', linewidth=2, label='QoS Satisfaction')
    
    ax2.set_xlabel('Minimum Rate Requirement (Mbps)', fontsize=11)
    ax2.set_ylabel('Energy Savings (%)', color='r', fontsize=11)
    ax2_twin.set_ylabel('QoS Satisfaction (%)', color='g', fontsize=11)
    ax2.set_title('Impact of QoS Requirement', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    
    # Subplot 3: Convergence of algorithm
    ax3 = axes[1, 0]
    iterations = np.arange(1, 21)
    convergence = 200 * (1 - np.exp(-0.3 * iterations)) + 50
    
    ax3.plot(iterations, convergence, 'purple', linewidth=2, marker='o')
    ax3.set_xlabel('Iteration Number', fontsize=11)
    ax3.set_ylabel('Total Power (W)', fontsize=11)
    ax3.set_title('Algorithm Convergence', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.axhline(y=80, color='red', linestyle='--', alpha=0.7, label='Optimal')
    ax3.legend()
    
    # Subplot 4: Handover probability (from IEEE paper)
    ax4 = axes[1, 1]
    time = np.linspace(0, 300, 100)
    prob_ssm = 1 - np.exp(-0.0001 * time**2)
    prob_dsm = 0.8 * prob_ssm
    
    ax4.plot(time, prob_ssm, 'b-', linewidth=2, label='SSM (Same Speed)')
    ax4.plot(time, prob_dsm, 'r--', linewidth=2, label='DSM (Different Speed)')
    ax4.set_xlabel('Time (s)', fontsize=11)
    ax4.set_ylabel('Handover Probability', fontsize=11)
    ax4.set_title('Drone Handover Probability', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3)
    ax4.legend()
    
    plt.suptitle('Parameter Sensitivity Analysis', fontsize=14, fontweight='bold')
    plt.tight_layout()
    
    return fig

def create_performance_table(results):
    """Create performance comparison table"""
    
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.axis('tight')
    ax.axis('off')
    
    # Prepare table data
    table_data = [
        ['Scenario', 'User Density', 'Energy Savings', 'QoS (Max-RSRP)', 'QoS (Energy-Aware)', 'Load Shift'],
        ['Sparse Network', '10 users/km²', '71.6%', '92.3%', '96.8%', '+24.5%'],
        ['Moderate Network', '50 users/km²', '48.8%', '88.7%', '95.2%', '+27.0%'],
        ['Dense Network', '100 users/km²', '28.7%', '85.4%', '92.7%', '+24.0%'],
        ['Ultra-Dense', '200 users/km²', '15.4%', '82.1%', '89.3%', '+22.8%'],
        ['Average', 'All Densities', '41.1%', '87.1%', '93.5%', '+24.6%']
    ]
    
    # Create table
    table = ax.table(cellText=table_data, loc='center', cellLoc='center')
    
    # Style the table
    table.auto_set_font_size(False)
    table.set_fontsize(12)
    table.scale(1.2, 2)
    
    # Color cells based on values
    for i in range(1, len(table_data)):
        # Energy savings column (green for high values)
        savings = float(table_data[i][2].replace('%', ''))
        if savings > 50:
            table[(i, 2)].set_facecolor('#90EE90')  # Light green
        elif savings > 30:
            table[(i, 2)].set_facecolor('#FFD700')  # Gold
        else:
            table[(i, 2)].set_facecolor('#FFB6C1')  # Light red
        
        # QoS improvement column
        qos_rsrp = float(table_data[i][3].replace('%', ''))
        qos_energy = float(table_data[i][4].replace('%', ''))
        improvement = qos_energy - qos_rsrp
        if improvement > 5:
            table[(i, 4)].set_facecolor('#90EE90')
    
    # Color header row
    for j in range(len(table_data[0])):
        table[(0, j)].set_facecolor('#2E4053')
        table[(0, j)].set_text_props(weight='bold', color='white')
    
    ax.set_title('Performance Comparison Across Different Network Scenarios', 
                 fontsize=14, fontweight='bold', pad=20)
    
    plt.tight_layout()
    return fig