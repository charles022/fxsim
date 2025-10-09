import simpy
import pandas as pd
import os
import time
from . import processes
from .components import Train

class Simulation:
    """Manages the SimPy environment and all simulation components."""
    def __init__(self, config, schedule):
        self.env = simpy.Environment()
        self.config = config
        self.schedule = schedule
        self.event_log = []
        self.train_counter = 0

    def setup_resources(self):
        """Creates all SimPy resources based on the config."""
        self.drivers = simpy.Resource(self.env, capacity=self.config['num_drivers'])
        num_belts = max(self.config['belt_destination_map'].values()) + 1
        self.belts = [simpy.Resource(self.env, capacity=1) for _ in range(num_belts)]
        self.train_slots = [simpy.PriorityResource(self.env, capacity=self.config['trains_per_set']) for _ in range(self.config['num_door_sets'])]
        
        # Buffers for packages waiting at each door set
        self.package_buffers = {i: {dest: [] for dest in self.config['belt_destination_map']} for i in range(self.config['num_door_sets'])}

    def start_processes(self):
        """Initializes the main processes of the simulation."""
        self.env.process(processes.trailer_arrival_process(self.env, self))
        
        for i in range(self.config['num_door_sets']):
            self.env.process(processes.loading_dispatch_policy(self.env, self, i))

    def run(self):
        """Runs the simulation until the specified duration."""
        self.env.run(until=self.config['run_duration_minutes'])

    def log_event(self, event_type, entity_id, details=""):
        """Appends an event to the log."""
        self.event_log.append({
            "Timestamp": self.env.now,
            "EventType": event_type,
            "EntityID": entity_id,
            "Details": details
        })

    def save_results(self):
        """Saves the event log to a CSV file in a timestamped results folder."""
        if not self.event_log:
            print("Warning: No events were logged. Results will not be saved.")
            return None
            
        timestamp = time.strftime("%Y-%m-%d_%H%M%S")
        run_name = f"{timestamp}_{self.config['active_strategy']}"
        output_folder = os.path.join("results", run_name)
        os.makedirs(output_folder, exist_ok=True)
        
        log_df = pd.DataFrame(self.event_log)
        log_df.to_csv(os.path.join(output_folder, "event_log.csv"), index=False)
        return output_folder
