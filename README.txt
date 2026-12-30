# SANJH — Neighbourhood Energy Flexibility Prototype

## What is included
- `app.py`: interactive Streamlit dashboard
- `SANJH_Simulation.ipynb`: Jupyter Notebook version of the simulation
- `requirements.txt`: Python libraries needed

## Run the dashboard (Windows 11)
1. Extract this ZIP file.
2. Open Anaconda Prompt.
3. Change directory to this folder, for example:
   `cd Downloads\SANJH_Prototype`
4. Install libraries:
   `python -m pip install -r requirements.txt`
5. Start the dashboard:
   `python -m streamlit run app.py`
6. A browser tab should open with the SANJH dashboard.

## Run the notebook
Open Anaconda Navigator → Jupyter Notebook, browse to this folder and open
`SANJH_Simulation.ipynb`. Run the cells from top to bottom.

## Important
All hourly demand and solar values are illustrative synthetic inputs. The dashboard
is a software demonstration, not a validated engineering design or a real-time
control system. Battery efficiency is modelled as 90% round-trip, split equally
between charging and discharging. Validate all assumptions before using results
as project claims.
