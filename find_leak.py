import wntr
import pandas as pd
import numpy as np

BASE_INP = "small_block.inp"     # model without leak
CSV_FILE = "pressures_leak.csv"     # measured pressures with leak at some node

LEAK_CMH = 0.005                     # assumed leak size (m3/h)

# we have pressure sensors only at these nodes
SENSOR_NODES = ["J3", "J5", "J7", "J9"]

# we assume leak can only be at these consumer nodes
CANDIDATE_NODES = ["J3", "J4", "J5", "J6", "J7", "J8", "J9", "J10"]

# ---------------------------------------------------------
# load measured pressures
# ---------------------------------------------------------

meas = pd.read_csv(CSV_FILE)
meas = meas.set_index("node")   # so we can do meas.loc["J3", "pressure"]

best_node = None
best_error = None

# ---------------------------------------------------------
# try leak at each candidate node
# ---------------------------------------------------------

for node_id in CANDIDATE_NODES:
    # 1) load a fresh copy of the base network
    wn = wntr.network.WaterNetworkModel(BASE_INP)

    # 2) add extra demand (leak) at this node
    j = wn.get_node(node_id)
    if j.demand_timeseries_list:
        ts = j.demand_timeseries_list[0]
        ts.base_value += LEAK_CMH
    else:
        ts = wntr.network.elements.DemandTimeseries(base_value=LEAK_CMH)
        j.demand_timeseries_list.append(ts)

    # 3) run simulation
    sim = wntr.sim.EpanetSimulator(wn)
    results = sim.run_sim()
    pressure = results.node["pressure"].iloc[0]  # Series: node -> pressure

    # 4) compute squared error on sensor nodes
    error = 0.0
    for s in SENSOR_NODES:
        p_model = pressure[s]
        p_measured = meas.loc[s, "pressure"]
        error += abs(p_model - p_measured)#np.sqrt((p_model - p_measured) ** 2)

    print(f"node {node_id}: error = {error:.4f}")

    # 5) keep the best node
    if best_error is None or error < best_error:
        best_error = error
        best_node = node_id

print("\nBest leak location:", best_node)
print("Error at best node:", best_error)
