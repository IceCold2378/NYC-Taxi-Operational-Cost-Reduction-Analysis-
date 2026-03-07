# 🚕 NYC Taxi Operational Analytics — Real-Time Streaming Pipeline

**Author:** Pritish Kannan  
**Stack:** Kafka · Kubernetes · Neo4j · PySpark · Docker

> A scalable, cloud-native data pipeline architected to ingest 5,000+ taxi trip 
> events per second, perform real-time graph analytics on mobility patterns, 
> and surface route optimization insights using Neo4j and Apache Kafka.

## Project Overview
This project focuses on modeling mobility patterns in the Bronx using NYC Yellow Taxi trip data. The goal was to build a scalable data processing pipeline capable of handling both static historical data and real-time streaming analytics using graph data structures.

## Architecture



The project was executed in two distinct phases:

### Phase 1: Docker-Based Graph Processing
We created an isolated environment using **Docker** to analyze static historical data.
* **Tech Stack:** Docker, Neo4j Community Edition, Python.
* [cite_start]**Methodology:** A custom `Dockerfile` automated the installation of the Graph Data Science (GDS) plugin[cite: 12]. [cite_start]We implemented algorithms like **Breadth-First Search (BFS)** and **PageRank** to identify key transportation hubs[cite: 20].
* [cite_start]**Results:** Location ID **159** was identified as a major hub with the highest PageRank score (3.23)[cite: 49].

### Phase 2: Scalable Kubernetes Pipeline
[cite_start]We transitioned to a cloud-native architecture using **Kubernetes** for real-time data ingestion and stream analytics[cite: 21].
* **Tech Stack:** Kubernetes (Minikube), Apache Kafka, Apache Zookeeper, Kafka Connect, Neo4j.
* **Methodology:**
    * [cite_start]**Orchestration:** Deployed Zookeeper and Kafka brokers using custom YAML manifests to handle message queuing[cite: 34].
    * [cite_start]**Streaming:** A Python producer simulated real-time taxi trip streams, which were consumed by the **Kafka Connect Neo4j Sink Connector** to dynamically update the graph structure[cite: 43].
    * [cite_start]**Scalability:** The system maintained low latency (2-3 seconds) between data production and graph updates[cite: 109].

## File Structure
* `/Phase-1-Docker`: Contains the `Dockerfile` and Python scripts (`data_loader.py`, `interface.py`) for static data loading and graph algorithms.
* `/Phase-2-Kubernetes`: Contains Kubernetes manifests (`.yaml`) for deploying the distributed system (Zookeeper, Kafka, Neo4j, Connector) and the updated `interface.py`.

---

## 📊 Key Results

- ⚡ **5,000+ events/second** ingested via Kafka with low-latency graph updates (2–3 sec)
- 🗺️ Identified **Location ID 159** as the highest-traffic hub (PageRank: 3.23)
- 📦 Fully containerized — runs end-to-end with Minikube + Docker Desktop

## How to Run

### Prerequisites
* **Docker Desktop** (for Phase 1 & 2)
* **Minikube** (for Phase 2)
* **kubectl** (Command line tool for Kubernetes)
* **Helm** (Package manager for Kubernetes)
* **Python 3.9+** (with `neo4j`, `pandas`, `kafka-python` installed)

### Phase 1: Static Graph Analysis (Docker)
1.  **Navigate to the folder:**
    ```bash
    cd Phase-1-Docker
    ```

2.  **Build the Docker image:**
    ```bash
    docker build -t project1-phase1 .
    ```

3.  **Run the container:**
    This starts Neo4j and automatically executes the `data_loader.py` script to ingest the data.
    ```bash
    docker run -p 7474:7474 -p 7687:7687 project1-phase1
    ```

4.  **Execute Algorithms:**
    Open a new terminal and run the interface script to perform BFS and PageRank.
    ```bash
    python3 interface.py
    ```

### Phase 2: Real-Time Streaming Pipeline (Kubernetes)
1.  **Start Minikube:**
    ```bash
    minikube start --memory=4096 --cpus=2
    ```

2.  **Deploy Zookeeper & Kafka:**
    Navigate to the Phase 2 folder and apply the manifests.
    ```bash
    cd Phase-2-Kubernetes
    kubectl apply -f zookeeper-setup.yaml
    kubectl apply -f kafka-setup.yaml
    ```
    *Wait for the pods to be in `Running` state (check with `kubectl get pods`).*

3.  **Deploy Neo4j using Helm:**
    Add the Neo4j Helm repository and install using the custom values file.
    ```bash
    helm repo add neo4j [https://helm.neo4j.com/neo4j](https://helm.neo4j.com/neo4j)
    helm install my-neo4j-deployment neo4j/neo4j -f neo4j-values.yaml
    ```

4.  **Deploy Kafka Connect:**
    ```bash
    kubectl apply -f kafka-neo4j-connector.yaml
    ```

5.  **Establish Port Forwarding:**
    To allow your local Python scripts to communicate with the cluster, open **two separate terminal windows** and run:

    *Terminal A (Neo4j Access):*
    ```bash
    kubectl port-forward svc/my-neo4j-deployment 7474:7474 7687:7687
    ```

    *Terminal B (Kafka Access):*
    ```bash
    kubectl port-forward svc/kafka-service 9092:9092
    ```

6.  **Run the Data Producer:**
    Start the stream of taxi trip data.
    ```bash
    python3 data_producer.py
    ```

7.  **Run Graph Analysis:**
    Execute the interface script to query the live graph.
    ```bash
    python3 interface.py
    ```

## References
1.  [cite_start]Neo4j Graph Data Science Library Documentation[cite: 139].
2.  [cite_start]NYC Taxi and Limousine Commission Trip Data[cite: 140].
3.  [cite_start]Neo4j Official Docker Deployment Guide[cite: 141].
4.  [cite_start]Apache Kafka Documentation[cite: 142].
5.  [cite_start]Kubernetes Documentation[cite: 143].
