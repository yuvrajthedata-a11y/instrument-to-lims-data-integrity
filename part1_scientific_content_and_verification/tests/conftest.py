import os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ("2_reference_calculator", "3_interface_test_cases"): sys.path.insert(0, os.path.join(H, d))
