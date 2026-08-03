Title: Battery Management System (BMS) Simulation in Python
This project implements a dynamic Battery Management System (BMS) simulation built in Python.
Designed to model real-world Lithium-ion cell behavior under varying loads, the system tracks key battery performance indicators including State of Charge (SOC), State of Health (SOH), and Thermal Dynamics with integrated active cooling control logic.
Key Features
SOC Estimation via Coulomb Counting: Continuously tracks remaining capacity based on real-time charge/discharge current profiles.
SOH & Capacity Degradation Modeling: Simulates battery aging and cell degradation through cycle-counting and dynamic internal resistance updates.
Thermal Management System: Models Joule heating (P= I^2*R) and models active thermal regulation (cooling fan activation) when cell temperature crosses critical safety thresholds (35 degree celsius).
Dynamic Load Profile Testing: Simulates realistic driving or operational cycles (Discharge-Rest-Charge) to evaluate system stability and thermal response.
Data Visualization: Built-in Matplotlib dashboards for real-time tracking of terminal voltage, state percentages, and thermal performance.
