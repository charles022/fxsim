import pandas as pd
import json
import os

def analyze_run(run_folder_path):
    """Reads the event log from a run and computes summary KPIs."""
    event_log_path = os.path.join(run_folder_path, "event_log.csv")
    if not os.path.exists(event_log_path):
        print(f"Error: event_log.csv not found in {run_folder_path}")
        return

    df = pd.read_csv(event_log_path)
    kpis = {}

    # --- Calculate KPIs using Pandas ---

    # 1. Total Throughput
    unloaded_packages = df[df['EventType'] == 'PACKAGE_UNLOADED']
    kpis['total_throughput'] = len(unloaded_packages)

    # 2. Average Package Cycle Time
    if not unloaded_packages.empty:
        # Get creation times from package buffers (a simplification for this demo)
        # A more robust method would log package creation
        pkg_creation_events = df[df['EventType'] == 'TRAILER_UNLOADED']
        # This part requires more complex logic to trace exact creation time. 
        # For now, we estimate based on trailer unload time.
        # This demonstrates the concept.
        kpis['avg_cycle_time_minutes'] = "Not fully implemented in this baseline"

    # 3. Average Train Queue Time at Belt
    train_arrivals = df[df['EventType'] == 'ARRIVED_AT_BELT'].set_index('EntityID')['Timestamp']
    train_gets_belt = df[df['EventType'] == 'BELT_ACQUIRED'].set_index('EntityID')['Timestamp']
    
    # Align the two series and calculate the difference
    queue_times = train_gets_belt - train_arrivals
    if not queue_times.empty:
        kpis['avg_train_queue_time_minutes'] = round(queue_times.mean(), 2)
        kpis['max_train_queue_time_minutes'] = round(queue_times.max(), 2)
    else:
        kpis['avg_train_queue_time_minutes'] = 0
        kpis['max_train_queue_time_minutes'] = 0

    # --- Save Summary ---
    summary_path = os.path.join(run_folder_path, "summary_kpis.json")
    with open(summary_path, 'w') as f:
        json.dump(kpis, f, indent=4)
        
    print("KPI Summary:")
    print(json.dumps(kpis, indent=4))
