"""Append English display labels without modifying any version 1.1.0 fields."""
from run import MODEL
import csv
labels="""Ambitious conventional insulation
Ambitious ecological insulation
Conventional passive-house retrofit
Ecological passive-house retrofit
Standard conventional insulation
Standard ecological insulation
Wood-aluminium replacement windows
Passive-house windows
Ecological passive-house windows
PVC replacement windows
Glazing replacement
Decentralised ventilation units
Ventilation with heat recovery
Mechanical extract ventilation
Central ventilation
Ceiling heating
Underfloor heating
Low-temperature radiator
Fan-assisted radiators
Wall heating
External shading
Balcony addition
Step-free entrance
Green facade
Shared electric-car charging
Intensive green roof
Lift
Private charging points
Roof gardens
Large rooftop PV
Small rooftop PV
Medium rooftop PV
PV roof tiles
PV pergola
Solar thermal collectors
Bidirectional charging
Efficient appliances
Flexible load management
Flexible storage management
Large battery
Small battery
Thermal flexibility
Wastewater heat pump
Biomass boiler
Decentralised air-source heat pump
Ground-source heat pump
District heating
Groundwater heat pump
Green gas
Central air-source heat pump
Balcony PV
Car sharing
Electric cooker
Facade-integrated PV
LED lighting
Shower drain heat recovery""".splitlines()
with (MODEL/'cards.csv').open(encoding='utf8') as f: rows=list(csv.DictReader(f))
assert len(rows)==len(labels)==56
with open('Table_S1.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['english',*rows[0],'exception'],lineterminator='\n')
    w.writeheader()
    for r,label in zip(rows,labels):
        w.writerow(dict(english=label,**r,exception='Remove PV limit on storage credit' if r['id']=='flexible_battery_charging' else ''))
