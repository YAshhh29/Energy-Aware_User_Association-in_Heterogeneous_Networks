"""
SIMULATION ENGINE: Core simulation logic for HetNet analysis
"""

import numpy as np
import matplotlib.pyplot as plt

class HetNetSimulator:
    """Simulation engine for HetNet energy-aware association"""
    
    def __init__(self):
        # Network parameters
        self.area_radius = 500  # meters
        self.macro_params = {
            'tx_power': 46,  # dBm
            'static_power': 130,  # W
            'delta_power': 4.7,
            'sleep_power': 75,
            'height': 30,  # meters
            'coverage': 500  # meters
        }
        
        self.small_cell_params = {
            'tx_power': 30,  # dBm
            'static_power': 6.8,  # W
            'delta_power': 2.6,
            'sleep_power': 0.5,
            'height': 10,  # meters
            'coverage': 100  # meters
        }
        
        # Channel parameters
        self.frequency = 2.0  # GHz
        self.bandwidth = 10e6  # 10 MHz
        self.noise_density = 10**(-174/10)  # W/Hz
        self.spectral_efficiency = 0.6
        
    def calculate_path_loss(self, distance, bs_type='macro'):
        """Calculate path loss in dB"""
        if bs_type == 'macro':
            return 28.0 + 22 * np.log10(distance + 1e-6) + 20 * np.log10(self.frequency)
        else:  # small cell
            return 32.4 + 20 * np.log10(distance + 1e-6) + 20 * np.log10(self.frequency)
    
    def calculate_sinr(self, tx_power, distance, bs_type='macro', interference=1e-12):
        """Calculate SINR for a user"""
        # Path loss
        pl_db = self.calculate_path_loss(distance, bs_type)
        
        # Received power
        tx_power_w = 10**((tx_power - 30)/10)  # Convert dBm to W
        rx_power = tx_power_w * 10**(-pl_db/10)
        
        # Noise power
        noise_power = self.noise_density * self.bandwidth
        
        # SINR
        sinr = rx_power / (noise_power + interference)
        return 10 * np.log10(sinr + 1e-10)  # Return in dB
    
    def calculate_rate(self, sinr_db):
        """Calculate achievable data rate from SINR"""
        sinr_linear = 10**(sinr_db/10)
        rate = self.bandwidth * self.spectral_efficiency * np.log2(1 + sinr_linear)
        return rate / 1e6  # Convert to Mbps
    
    def max_rsrp_association(self, users, small_cells):
        """Max-RSRP association policy"""
        associations = []
        user_rates = []
        
        for user in users:
            best_sinr = -np.inf
            best_rate = 0
            best_bs = 'macro'
            
            # Check macro BS (always at origin)
            distance = np.linalg.norm(user)
            sinr_macro = self.calculate_sinr(self.macro_params['tx_power'], distance, 'macro')
            rate_macro = self.calculate_rate(sinr_macro)
            
            if rate_macro > best_rate:
                best_rate = rate_macro
                best_sinr = sinr_macro
                best_bs = 'macro'
            
            # Check small cells
            for sc in small_cells:
                distance = np.linalg.norm(user - sc)
                sinr_sc = self.calculate_sinr(self.small_cell_params['tx_power'], distance, 'small')
                rate_sc = self.calculate_rate(sinr_sc)
                
                if rate_sc > best_rate:
                    best_rate = rate_sc
                    best_sinr = sinr_sc
                    best_bs = 'small'
            
            associations.append(best_bs)
            user_rates.append(best_rate)
        
        return associations, user_rates
    
    def energy_aware_association(self, users, small_cells, lambda_param=0.1):
        """Energy-aware association policy using Lagrangian relaxation"""
        associations = []
        user_rates = []
        
        # Simplified energy-aware algorithm
        for user in users:
            # Calculate rates to all base stations
            distance_macro = np.linalg.norm(user)
            sinr_macro = self.calculate_sinr(self.macro_params['tx_power'], distance_macro, 'macro')
            rate_macro = self.calculate_rate(sinr_macro)
            
            # Calculate energy cost
            energy_macro = self.macro_params['static_power'] + self.macro_params['delta_power'] * (10**((self.macro_params['tx_power'] - 30)/10))
            
            # Check small cells
            best_sc_rate = 0
            best_sc_energy = float('inf')
            
            for sc in small_cells:
                distance = np.linalg.norm(user - sc)
                sinr_sc = self.calculate_sinr(self.small_cell_params['tx_power'], distance, 'small')
                rate_sc = self.calculate_rate(sinr_sc)
                energy_sc = self.small_cell_params['static_power'] + self.small_cell_params['delta_power'] * (10**((self.small_cell_params['tx_power'] - 30)/10))
                
                if rate_sc >= 2.0:  # Minimum rate requirement
                    cost_sc = energy_sc - lambda_param * rate_sc
                    if cost_sc < best_sc_energy:
                        best_sc_energy = cost_sc
                        best_sc_rate = rate_sc
            
            # Decision: prefer small cells for energy efficiency if rate is acceptable
            if best_sc_rate >= 2.0 and best_sc_rate >= 0.8 * rate_macro:
                associations.append('small')
                user_rates.append(best_sc_rate)
            else:
                associations.append('macro')
                user_rates.append(rate_macro)
        
        return associations, user_rates
    
    def calculate_power_consumption(self, associations, small_cells):
        """Calculate total network power consumption"""
        total_power = 0
        
        # Macro BS (always active)
        macro_users = associations.count('macro')
        macro_load = macro_users / max(len(associations), 1)
        total_power += (self.macro_params['static_power'] + 
                       self.macro_params['delta_power'] * (10**((self.macro_params['tx_power'] - 30)/10)) * macro_load)
        
        # Small cells (only active if serving users)
        small_users = associations.count('small')
        if small_users > 0:
            small_load = small_users / len(associations)
            for _ in range(len(small_cells)):
                total_power += (self.small_cell_params['static_power'] + 
                              self.small_cell_params['delta_power'] * (10**((self.small_cell_params['tx_power'] - 30)/10)) * small_load)
        else:
            # Small cells in sleep mode
            total_power += len(small_cells) * self.small_cell_params['sleep_power']
        
        return total_power
    
    def generate_network_topology(self, user_density, small_cell_density):
        """Generate random network topology"""
        area = np.pi * (self.area_radius/1000)**2  # km²
        
        # Generate users
        n_users = int(area * user_density)
        users = np.random.uniform(-self.area_radius, self.area_radius, (n_users, 2))
        
        # Generate small cells
        n_small_cells = int(area * small_cell_density)
        small_cells = np.random.uniform(-self.area_radius*0.8, self.area_radius*0.8, (n_small_cells, 2))
        
        return users, small_cells

def run_comprehensive_simulation():
    """Run comprehensive simulation for different scenarios"""
    simulator = HetNetSimulator()
    
    results = []
    
    # Test different user densities
    user_densities = [10, 20, 30, 50, 100, 150, 200]
    small_cell_density = 2  # cells/km²
    
    for u_density in user_densities:
        # Generate network
        users, small_cells = simulator.generate_network_topology(u_density, small_cell_density)
        
        # Run Max-RSRP
        assoc_rsrp, rates_rsrp = simulator.max_rsrp_association(users, small_cells)
        power_rsrp = simulator.calculate_power_consumption(assoc_rsrp, small_cells)
        
        # Run Energy-Aware
        assoc_energy, rates_energy = simulator.energy_aware_association(users, small_cells)
        power_energy = simulator.calculate_power_consumption(assoc_energy, small_cells)
        
        # Calculate metrics
        if power_rsrp > 0:
            energy_savings = 100 * (power_rsrp - power_energy) / power_rsrp
        else:
            energy_savings = 0
        
        # QoS satisfaction (rate ≥ 2 Mbps)
        qos_rsrp = np.sum(np.array(rates_rsrp) >= 2.0) / len(rates_rsrp) * 100
        qos_energy = np.sum(np.array(rates_energy) >= 2.0) / len(rates_energy) * 100
        
        results.append({
            'user_density': u_density,
            'energy_savings': energy_savings,
            'power_rsrp': power_rsrp,
            'power_energy': power_energy,
            'mean_rate_rsrp': np.mean(rates_rsrp),
            'mean_rate_energy': np.mean(rates_energy),
            'qos_rsrp': qos_rsrp,
            'qos_energy': qos_energy,
            'macro_load_rsrp': assoc_rsrp.count('macro') / len(assoc_rsrp) * 100,
            'macro_load_energy': assoc_energy.count('macro') / len(assoc_energy) * 100
        })
    
    return results