import simpy
import numpy as np
from .components import Package, Trailer, Train

def trailer_arrival_process(env, sim_model):
    """Reads the trailer schedule and spawns unload processes at the correct times."""
    for _, row in sim_model.schedule.iterrows():
        # Wait until the trailer's scheduled arrival time
        if env.now < row['ArrivalTime']:
            yield env.timeout(row['ArrivalTime'] - env.now)
        
        trailer = Trailer(
            id=f"Trailer-{row['TrailerOrigin']}-{int(row['ArrivalTime'])}",
            arrival_time=row['ArrivalTime'],
            unload_time=row['AvgUnloadTime'],
            nc_count=row['Total_NC_Count'],
            dest_mix={'A': row['Dest_A_Mix'], 'B': row['Dest_B_Mix'], 'C': row['Dest_C_Mix']},
            door_set=row['DoorSet']
        )
        env.process(trailer_unload_process(env, sim_model, trailer))

def trailer_unload_process(env, sim_model, trailer):
    """Simulates the unloading of a single trailer, generating packages."""
    sim_model.log_event("TRAILER_ARRIVED", trailer.id, f"Door Set {trailer.door_set}")
    
    # Simulate the time it takes to unload the entire trailer
    yield env.timeout(trailer.unload_time)

    # Generate packages based on the trailer's content
    destinations = np.random.choice(
        list(trailer.dest_mix.keys()),
        size=trailer.nc_count,
        p=list(trailer.dest_mix.values())
    )
    
    for i, dest in enumerate(destinations):
        pkg_id = f"{trailer.id}-Pkg{i}"
        pkg = Package(id=pkg_id, destination=dest, creation_time=env.now)
        sim_model.package_buffers[trailer.door_set][dest].append(pkg)
    
    sim_model.log_event("TRAILER_UNLOADED", trailer.id, f"{trailer.nc_count} packages created")

def loading_dispatch_policy(env, sim_model, door_set_id):
    """The 'brain' for a door set. Decides when to dispatch a train."""
    train_capacity = sim_model.config['carts_per_train'] * sim_model.config['cart_capacity']
    
    while True:
        # --- Baseline Strategy: DedicatedTrains ---
        if sim_model.config['active_strategy'] == "DedicatedTrains":
            for dest, buffer in sim_model.package_buffers[door_set_id].items():
                if len(buffer) >= train_capacity:
                    # We have a full load, let's dispatch a train
                    packages_for_train = buffer[:train_capacity]
                    sim_model.package_buffers[door_set_id][dest] = buffer[train_capacity:]
                    
                    sim_model.train_counter += 1
                    train_id = f"Train-{sim_model.train_counter}"
                    
                    # Create train carts (as SimPy Containers)
                    carts = [simpy.Container(env, capacity=sim_model.config['cart_capacity'], init=sim_model.config['cart_capacity']) for _ in range(sim_model.config['carts_per_train'])]
                    
                    train = Train(
                        id=train_id,
                        home_set_id=door_set_id,
                        carts=carts,
                        assigned_destination=dest
                    )
                    
                    env.process(train_journey_process(env, sim_model, train, packages_for_train))
                    # Break to re-evaluate buffers from the start
                    break 
        
        yield env.timeout(1) # Check buffers every 1 minute

def train_journey_process(env, sim_model, train, packages):
    """Models a single train's full round trip."""
    # 1. Request a train slot at its home door set
    train_slot_req = sim_model.train_slots[train.home_set_id].request(priority=2) # Baseline priority
    yield train_slot_req
    sim_model.log_event("TRAIN_DISPATCHED", train.id, f"To Dest {train.assigned_destination}")

    # 2. Request a driver from the global pool
    with sim_model.drivers.request() as driver_req:
        yield driver_req
        sim_model.log_event("DRIVER_ACQUIRED", train.id, "Traveling to belt")
        
        # 3. Travel to the destination belt
        yield env.timeout(sim_model.config['travel_time_to_belt'])
        belt_id = sim_model.config['belt_destination_map'][train.assigned_destination]
        target_belt = sim_model.belts[belt_id]
        
        sim_model.log_event("ARRIVED_AT_BELT", train.id, f"Waiting for Belt {belt_id}")
        
        # 4. Request the belt
        with target_belt.request() as belt_req:
            yield belt_req
            sim_model.log_event("BELT_ACQUIRED", train.id, f"Starting unload at Belt {belt_id}")
            
            # 5. Unload packages
            unload_duration = len(packages) * sim_model.config['unload_time_per_package']
            yield env.timeout(unload_duration)
            
            for pkg in packages:
                sim_model.log_event("PACKAGE_UNLOADED", pkg.id, f"From {train.id}")

    # 6. Driver is automatically released. Travel back empty.
    sim_model.log_event("RETURNING_EMPTY", train.id)
    yield env.timeout(sim_model.config['travel_time_empty'])

    # 7. Release the train slot to be used again.
    sim_model.train_slots[train.home_set_id].release(train_slot_req)
    sim_model.log_event("TRAIN_RETURNED", train.id, f"Slot at Door Set {train.home_set_id} is free")
