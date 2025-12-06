import pyarrow.parquet as pq
import pandas as pd
from neo4j import GraphDatabase
import time

class DataLoader:
    def __init__(self, uri, user, password):
        self.driver = None
        attempts = 0
        max_attempts = 20
        wait_time = 5
        passwords_to_try = [password, "project1phase1"]
        
        for current_password in passwords_to_try:
            while attempts < max_attempts:
                try:
                    self.driver = GraphDatabase.driver(
                        uri, 
                        auth=(user, current_password),
                        encrypted=False,
                        connection_timeout=30
                    )
                    with self.driver.session() as session:
                        result = session.run("CALL dbms.showCurrentUser()")
                        print("Successfully connected to Neo4j as:", result.single()[0])
                    break
                except Exception as e:
                    attempts += 1
                    print(f"Attempt {attempts}/{max_attempts} with password '{current_password}': {str(e)}")
                    time.sleep(wait_time)
            else:
                continue
            break
        else:
            raise Exception(f"Failed to connect after {max_attempts * len(passwords_to_try)} attempts")

    def close(self):
        if self.driver:
            self.driver.close()

    def load_transform_file(self, file_path):
        print(f"Loading data from {file_path}")
        trips = pq.read_table(file_path).to_pandas()
        
        bronx = [3, 18, 20, 31, 32, 46, 47, 51, 58, 59, 60, 69, 78, 81, 94, 119, 
                126, 136, 147, 159, 167, 168, 169, 174, 182, 183, 184, 185, 199, 
                200, 208, 212, 213, 220, 235, 240, 241, 242, 247, 248, 250, 254, 259]
        
        trips = trips[
            (trips['PULocationID'].isin(bronx)) & 
            (trips['DOLocationID'].isin(bronx)) &
            (trips['trip_distance'] > 0.1) &
            (trips['fare_amount'] > 2.5)
        ]

        trips['tpep_pickup_datetime'] = pd.to_datetime(trips['tpep_pickup_datetime'])
        trips['tpep_dropoff_datetime'] = pd.to_datetime(trips['tpep_dropoff_datetime'])

        with self.driver.session() as session:
            print("Creating constraints...")
            session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (l:Location) REQUIRE l.name IS UNIQUE")
            
            print("Loading data in batches...")
            batch_size = 1000
            total_batches = (len(trips) // batch_size) + 1
            
            for i in range(0, len(trips), batch_size):
                batch = trips.iloc[i:i+batch_size]
                print(f"Processing batch {i//batch_size + 1}/{total_batches}")
                
                query = """
                UNWIND $batch AS trip
                MERGE (pickup:Location {name: toInteger(trip.PULocationID)})
                MERGE (dropoff:Location {name: toInteger(trip.DOLocationID)})
                CREATE (pickup)-[:TRIP {
                    distance: toFloat(trip.trip_distance),
                    fare: toFloat(trip.fare_amount),
                    pickup_dt: datetime(trip.tpep_pickup_datetime),
                    dropoff_dt: datetime(trip.tpep_dropoff_datetime)
                }]->(dropoff)
                """
                session.run(query, {"batch": batch.to_dict('records')})
        
        print("Data loading completed successfully!")

def main():
    total_attempts = 5
    attempt = 0
    
    while attempt < total_attempts:
        try:
            print(f"\nAttempt {attempt + 1}/{total_attempts}")
            loader = DataLoader("neo4j://localhost:7687", "neo4j", "project1phase1")
            loader.load_transform_file("/var/lib/neo4j/import/yellow_tripdata_2022-03.parquet")
            loader.close()
            print("Data loaded successfully!")
            break
        except Exception as e:
            print(f"Error: {e}")
            attempt += 1
            if attempt < total_attempts:
                print("Waiting 10 seconds before retry...")
                time.sleep(10)
            else:
                print("Max attempts reached. Failed to load data.")

if __name__ == "__main__":
    main()