"""
visualize_network.py

Simple script to show what we can get out of an EPANET .inp file
using WNTR and matplotlib.

It:
  - loads small_block_fun.inp
  - prints some basic network info
  - runs a steady-state simulation
  - plots:
      * network map colored by elevation
      * network map colored by base demand
      * network map colored by pressure
      * bar chart of node elevations
      * bar chart of node pressures
      * bar chart of pipe diameters
      * bar chart of pipe lengths

Requires:
    pip install wntr matplotlib
"""

import wntr
import matplotlib.pyplot as plt

# for network maps
try:
    from wntr.graphics.network import plot_network
    HAS_PLOT_NETWORK = True
except ImportError:
    HAS_PLOT_NETWORK = False


def main():
    inp_file = "small_block.inp"

    # -------------------------------------------------------------
    # 1. Load the network
    # -------------------------------------------------------------
    wn = wntr.network.WaterNetworkModel(inp_file)

    print("Junctions:", list(wn.junction_name_list))
    print("Pipes:", list(wn.pipe_name_list))

    # -------------------------------------------------------------
    # 2. Simple static attributes (no simulation)
    # -------------------------------------------------------------

    # elevations (dict: node -> elevation)
    elev = wn.query_node_attribute("elevation")

    # base demands at junctions (dict: node -> base demand)
    # Note: if no demand, we set it to 0.0
    base_demand = {}
    for j_name in wn.junction_name_list:
        j = wn.get_node(j_name)
        if j.demand_timeseries_list:
            base_demand[j_name] = j.demand_timeseries_list[0].base_value
        else:
            base_demand[j_name] = 0.0

    # pipe diameters (mm)
    diam = wn.query_link_attribute("diameter")
    # pipe lengths (m)
    length = wn.query_link_attribute("length")

    # -------------------------------------------------------------
    # 3. Run steady-state simulation
    # -------------------------------------------------------------
    sim = wntr.sim.EpanetSimulator(wn)
    results = sim.run_sim()

    # pressures at all nodes at time 0
    pressure = results.node["pressure"].iloc[0]  # pandas Series: index=node, value=pressure

    # -------------------------------------------------------------
    # 4. Network maps (if plot_network is available)
    # -------------------------------------------------------------
    if HAS_PLOT_NETWORK:
        # 4a. Elevation map
        fig, ax = plt.subplots()
        plot_network(
            wn,
            node_attribute=elev,
            title="Network - node elevation [m]",
            ax=ax,
            node_size=100
        )
        ax.set_aspect("equal")
        plt.show()

        # 4b. Base demand map
        fig, ax = plt.subplots()
        plot_network(
            wn,
            node_attribute=base_demand,
            title="Network - base demand [m3/h]",
            ax=ax,
            node_size=100
        )
        ax.set_aspect("equal")
        plt.show()

        # 4c. Pressure map (from simulation)
        fig, ax = plt.subplots()
        plot_network(
            wn,
            node_attribute=pressure.to_dict(),
            title="Network - pressure [m] at t = 0",
            ax=ax,
            node_size=100
        )
        ax.set_aspect("equal")
        plt.show()
    else:
        print("wntr.graphics.network.plot_network not available - skipping network maps.")

    # -------------------------------------------------------------
    # 5. Bar chart: node elevations
    # -------------------------------------------------------------
    node_names = list(elev.keys())
    elev_values = [elev[n] for n in node_names]

    plt.figure()
    plt.bar(node_names, elev_values)
    plt.xlabel("Node")
    plt.ylabel("Elevation [m]")
    plt.title("Node elevations")
    plt.grid(True, axis="y")
    plt.tight_layout()
    plt.show()

    # -------------------------------------------------------------
    # 6. Bar chart: node pressures
    # -------------------------------------------------------------
    node_names_p = list(pressure.index)
    pressure_values = [pressure[n] for n in node_names_p]

    plt.figure()
    plt.bar(node_names_p, pressure_values)
    plt.xlabel("Node")
    plt.ylabel("Pressure [m]")
    plt.title("Node pressures at t = 0")
    plt.grid(True, axis="y")
    plt.tight_layout()
    plt.show()

    # -------------------------------------------------------------
    # 7. Bar chart: pipe diameters
    # -------------------------------------------------------------
    pipe_names = list(diam.keys())
    diam_values = [diam[p] for p in pipe_names]

    plt.figure()
    plt.bar(pipe_names, diam_values)
    plt.xlabel("Pipe")
    plt.ylabel("Diameter [mm]")
    plt.title("Pipe diameters")
    plt.grid(True, axis="y")
    plt.tight_layout()
    plt.show()

    # -------------------------------------------------------------
    # 8. Bar chart: pipe lengths
    # -------------------------------------------------------------
    length_values = [length[p] for p in pipe_names]

    plt.figure()
    plt.bar(pipe_names, length_values)
    plt.xlabel("Pipe")
    plt.ylabel("Length [m]")
    plt.title("Pipe lengths")
    plt.grid(True, axis="y")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
