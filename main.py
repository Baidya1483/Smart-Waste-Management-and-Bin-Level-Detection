from python_simulation.bin_simulator import execute_waste_simulation_engine, generate_fill_analysis_plots

def main():
    print("======================================================================")
    print("   INTELLIGENT URBAN INFRASTRUCTURE SMART WASTE MANAGEMENT SYSTEM     ")
    print("======================================================================\n")
    
    execute_waste_simulation_engine(steps=4)
    generate_fill_analysis_plots()
    
    print("\n[COMPLETE] Telemetry logs compiled inside data workspace folders successfully.")

if __name__ == "__main__":
    main()