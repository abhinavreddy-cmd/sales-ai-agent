# Save as generate_marinemax_inventory.py and run locally (recommended)
import pandas as pd
import numpy as np
import random
import os

random.seed(42)
np.random.seed(42)

OUTPUT_CSV = "marinemax_boats_1M.csv"
OUTPUT_SAMPLE_XLSX = "marinemax_boats_sample_5k.xlsx"

n_total = 10000
chunk_size = 100  # adjust if you want smaller/larger chunks
n_chunks = n_total // chunk_size

brands = ["Sea Ray","Boston Whaler","Galeon","Aquila","Grady-White","Aviara","Cruisers Yachts","Intrepid","Ocean Alexander","Contender","Scout","Pursuit"]
categories = ["Day Boat","Fishing","Yacht","Power Catamaran","Center Console","Cabin Cruiser","Performance","Skiff","Explorer"]
types = {
    "Day Boat": ["Bowrider","Deck Boat","Walkaround"],
    "Fishing": ["Center Console","Bay Boat","Tournament Fishing"],
    "Yacht": ["Flybridge","Sport Cruiser","Coupe Cruiser","Skydeck","Explorer Yacht"],
    "Power Catamaran": ["Cruiser","Sport Cat"],
    "Center Console": ["Fishing","Performance"],
    "Cabin Cruiser": ["Express Cruiser","Motor Yacht"],
    "Performance": ["Offshore","High Performance"],
    "Skiff": ["Utility"],
    "Explorer": ["Long-Range","Expedition"]
}
engine_types = ["Outboard","Inboard","Sterndrive","IPS","Jet","Pod Drive","Diesel Twin","Electric Hybrid"]
fuel_types = ["Gasoline","Diesel","Electric","Hybrid"]
locations = ["Oldsmar, FL","Fort Lauderdale, FL","Newport, RI","Annapolis, MD","San Diego, CA","Seattle, WA","Charleston, SC","Tortola, BVI","Fort Myers, FL","Sanibel, FL"]

def random_price(size_ft, category):
    base = 15000
    cat_multiplier = {"Day Boat":1.5,"Fishing":2.0,"Yacht":30.0,"Power Catamaran":10.0,"Center Console":3.0,"Cabin Cruiser":12.0,"Performance":5.0,"Skiff":0.9,"Explorer":50.0}
    rnd = np.random.normal(1.0, 0.15)
    price = max(12000, int((base + (size_ft**2 * 25)) * cat_multiplier.get(category,2.0) * rnd))
    return int(round(price/100.0)*100)

def make_description(row):
    return (f"{row['Brand']} {row['BoatName']} ({row['Year']}): {row['Size_ft']} ft {row['Type']} - "
            f"{row['Key_Specs']}. Comfortable for {row['Passenger_Capacity']} passengers. Ideal for {row['Category'].lower()} use.")

# Prepare output
if os.path.exists(OUTPUT_CSV):
    os.remove(OUTPUT_CSV)
cols = ["BoatID","BoatName","Brand","Category","Type","Year","Price_USD","Size_ft","EngineType","Horsepower","FuelType","FuelCapacity_gal","Passenger_Capacity","Key_Specs","Description","Location","Available"]
with open(OUTPUT_CSV,"w",encoding="utf-8") as f:
    f.write(",".join(cols)+"\n")

boat_id = 1
sample_rows = []
for chunk in range(n_chunks):
    rows = []
    for i in range(chunk_size):
        brand = random.choice(brands)
        size_ft = int(np.clip(np.random.normal(30 if brand in ["Sea Ray","Cruisers Yachts","Aviara"] else 35,8),14,120))
        category = random.choices(categories, weights=[18,15,6,4,12,10,6,10,3], k=1)[0]
        type_choice = random.choice(types.get(category,["Unknown"]))
        year = random.randint(2015,2025)
        price = random_price(size_ft, category)
        engine = random.choice(engine_types)
        hp = int(np.clip(np.random.normal(300 if engine in ["Outboard","Sterndrive"] else 800, 120), 40, 4000))
        fuel = random.choice(fuel_types)
        fuel_capacity = int(np.clip(abs(np.random.normal(150 if size_ft<30 else 300,80)),10,4000))
        pax = int(np.clip(np.random.poisson(8 if size_ft<30 else 12),1,50))
        key_specs = f"{hp} HP {engine}, {fuel} engine, {fuel_capacity} gal fuel"
        name_variant = random.choice(["Sport","Elite","Classic","Signature","Nomad","Conquest","Sundancer","Voyager","Mariner","Explorer"])
        boat_name = f"{brand.split()[0]} {name_variant} {size_ft}"
        location = random.choice(locations)
        available = random.choices(["In Stock","Available on Order","Sold"], weights=[70,20,10], k=1)[0]
        row = [boat_id, boat_name, brand, category, type_choice, year, price, size_ft, engine, hp, fuel, fuel_capacity, pax, key_specs, "", location, available]
        row[14] = make_description(dict(zip(cols,row)))
        rows.append(row)
        if chunk == 0 and len(sample_rows) < 5000:
            sample_rows.append(dict(zip(cols,row)))
        boat_id += 1
    # append chunk to CSV
    pd.DataFrame(rows, columns=cols).to_csv(OUTPUT_CSV, mode="a", index=False, header=False, encoding="utf-8")
# Save preview
pd.DataFrame(sample_rows).to_excel(OUTPUT_SAMPLE_XLSX, index=False)
print("Done. Files:", OUTPUT_CSV, OUTPUT_SAMPLE_XLSX)
