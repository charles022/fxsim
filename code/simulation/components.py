from dataclasses import dataclass, field
from typing import List, Dict


# entities of our discreet event based simulation
# ie dynamic entities that move through the system
@dataclass
class Package:
    id: str
    destination: str
    creation_time: float

@dataclass
class Train:
    id: str
    home_set_id: int
    carts: List[object] # List of SimPy Containers
    assigned_destination: str
    state: str = "IDLE"

@dataclass
class Trailer:
    id: str
    arrival_time: int
    # due_opdate: datetime.date
    # due_sort: str
    unload_time: float
    nc_count: int
    dest_mix: Dict[str, float]
    door_set: int
