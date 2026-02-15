import analysis
import pandas as pd
import numpy as np

#this is to test the severity
# def test_genetic_algorithm():
#     print("🧪 Testing Genetic Algorithm Severity-Awareness...")

#     # 1. Setup Mock Data
#     # Start Coords (Base Station): Chennai center
#     base = (13.0827, 80.2707)
    
#     # We create two points:
#     # Point A: Very close but NORMAL risk
#     # Point B: Further away but HIGH risk
#     points = [
#         [13.0830, 80.2710], # Point A (Close)
#         [13.0900, 80.2800]  # Point B (Far)
#     ]
#     names = ["Area A (Close/Normal)", "Area B (Far/High)"]
    
#     # Risk Scores: Normal=1, High=3
#     risk_scores = [1, 3]

#     # 2. Initialize the Optimizer
#     optimizer = analysis.GeneticPatrolOptimizer(points, names, risk_scores, base)

#     # 3. Run the Evolution
#     print("🔄 Evolving best route...")
#     route_df, distance = optimizer.evolve()

#     # 4. Verify Results
#     print("\n--- Optimized Route Result ---")
#     print(route_df[['area']])
#     print(f"Total Optimized Distance: {distance:.2f} km")

#     # 5. Logic Check
#     first_stop = route_df.iloc[1]['area']
#     if "High" in first_stop:
#         print("\n✅ TEST PASSED: GA prioritized the High-Risk area despite the distance.")
#     else:
#         print("\n❌ TEST FAILED: GA chose the closest point and ignored risk severity.")

# if __name__ == "__main__":
#     test_genetic_algorithm()

# this is to test the closeness

import analysis
import pandas as pd
import numpy as np

def test_ga_equal_risk():
    print("🧪 Testing GA Tie-Breaking (Equal High Risk)...")

    # 1. Setup Mock Data
    base = (13.0827, 80.2707) # Chennai center
    
    # Point A: Very close
    # Point B: Much farther away
    points = [
        [13.0830, 80.2710], # Point A (Close)
        [13.1500, 80.3500]  # Point B (Very Far)
    ]
    names = ["Area A (Close/High)", "Area B (Far/High)"]
    
    # SCENARIO: Both have the exact same HIGH risk score
    risk_scores = [3, 3]

    # 2. Initialize the Optimizer
    optimizer = analysis.GeneticPatrolOptimizer(points, names, risk_scores, base)

    # 3. Run the Evolution
    print("🔄 Evolving best route for equal risks...")
    route_df, distance = optimizer.evolve()

    # 4. Verify Results
    print("\n--- Optimized Route Result ---")
    print(route_df[['area']])
    print(f"Total Optimized Distance: {distance:.2f} km")

    # 5. Logic Check
    # Since risks are equal, the GA must pick the closest point (Area A) to be efficient.
    first_stop = route_df.iloc[1]['area']
    if "Area A" in first_stop:
        print("\n✅ TEST PASSED: With equal risks, the GA correctly prioritized the closer area to save distance.")
    else:
        print("\n❌ TEST FAILED: The GA chose the farther route despite risk scores being identical.")

if __name__ == "__main__":
    test_ga_equal_risk()