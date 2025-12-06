# Scalable Graph Processing Pipeline: Docker & Kubernetes

**Author:** Pritish Kannan  
[cite_start]**Course:** CSE 511: Data Processing at Scale (Spring 2025) [cite: 1, 2]

## Project Overview
[cite_start]This project focuses on modeling mobility patterns in the Bronx using NYC Yellow Taxi trip data[cite: 13]. [cite_start]The goal was to build a scalable data processing pipeline capable of handling both static historical data and real-time streaming analytics using graph data structures[cite: 15, 16].

## Architecture


The project was executed in two distinct phases:

### Phase 1: Docker-Based Graph Processing
[cite_start]We created an isolated environment using **Docker** to analyze static historical data[cite: 5].
* **Tech Stack:** Docker, Neo4j Community Edition, Python.
* [cite_start]**Methodology:** A custom `Dockerfile` automated the installation of the Graph Data Science (GDS) plugin[cite: 7]. [cite_start]We implemented algorithms like **Breadth-First Search (BFS)** and **PageRank** to identify key transportation hubs[cite: 15].
* [cite_start]**Results:** Location ID **159** was identified as a major hub with the highest PageRank score (3.23), while peripheral locations like ID 235 had significantly lower scores[cite: 44, 45].

### Phase 2: Scalable Kubernetes Pipeline
[cite_start]We transitioned to a cloud-native architecture using **Kubernetes** for real-time data ingestion and stream analytics[cite: 16].
* [cite_start]**Tech Stack:** Kubernetes (Minikube), Apache Kafka, Apache Zookeeper, Kafka Connect, Neo4j[cite: 28, 29].
* **Methodology:**
    * [cite_start]**Orchestration:** Deployed Zookeeper and Kafka brokers using custom YAML manifests to handle message queuing[cite: 29, 30].
    * [cite_start]**Streaming:** A Python producer simulated real-time taxi trip streams, which were consumed by the **Kafka Connect Neo4j Sink Connector** to dynamically update the graph structure[cite: 36, 38].
    * [cite_start]**Scalability:** The system maintained low latency (2-3 seconds) between data production and graph updates[cite: 104].

## File Structure
* `/Phase-1-Docker`: Contains the `Dockerfile` and Python scripts for static data loading and graph algorithms.
* `/Phase-2-Kubernetes`: Contains Kubernetes manifests (`.yaml`) for deploying the distributed system and the updated interface script.

## References
1. [cite_start]Neo4j Graph Data Science Library Documentation[cite: 134].
2. [cite_start]NYC Taxi and Limousine Commission Trip Data[cite: 135].
3. [cite_start]Apache Kafka Documentation[cite: 137].