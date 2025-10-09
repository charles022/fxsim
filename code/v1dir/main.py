import yaml
import pandas as pd
import os
from simulation.model import Simulation
from analysis.process_results import analyze_run

def main():
    """Main entry point to configure, run, and analyze the simulation."""
    # 1. Load Configuration
    config_path = 'config/scenario_baseline.yaml'
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    # 2. Load Input Data
    trailer_schedule = pd.read_csv('data/trailer_schedule.csv')

    # 3. Initialize and Set Up the Simulation Model
    sim = Simulation(config, trailer_schedule)
    sim.setup_resources()
    sim.start_processes()

    # 4. Run the Simulation
    print(f"--- Starting simulation with strategy: {config['active_strategy']} ---")
    sim.run()
    print("--- Simulation finished ---")

    # 5. Save Results and Trigger Analysis
    output_folder = sim.save_results()
    if output_folder:
        print(f"--- Analyzing results from {output_folder} ---")
        analyze_run(output_folder)
        print("--- Analysis complete ---")

if __name__ == '__main__':
    main()
