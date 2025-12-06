FROM neo4j:4.4

# Install required system packages
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    wget \
    git \
    unzip \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip and install Python packages
RUN pip3 install --upgrade pip && \
    pip3 install neo4j pandas pyarrow

# Download the dataset
RUN wget https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2022-03.parquet \
    -P /var/lib/neo4j/import/

RUN mkdir -p /var/lib/neo4j/import && \
    chmod -R 777 /var/lib/neo4j/import
# Install GDS plugin
RUN wget https://github.com/neo4j/graph-data-science/releases/download/2.3.1/neo4j-graph-data-science-2.3.1.jar \
    -P /var/lib/neo4j/plugins/

# Copy our Python files
WORKDIR /var/lib/neo4j/import
COPY data_loader.py interface.py /var/lib/neo4j/import/

RUN chown -R neo4j:neo4j /var/lib/neo4j/import

# Configure Neo4j
RUN echo "dbms.security.procedures.unrestricted=gds.*" >> /var/lib/neo4j/conf/neo4j.conf && \
    echo "dbms.security.procedures.whitelist=gds.*" >> /var/lib/neo4j/conf/neo4j.conf && \
    echo "dbms.default_listen_address=0.0.0.0" >> /var/lib/neo4j/conf/neo4j.conf

# Expose ports
EXPOSE 7474 7687

# Set auth and startup command
ENV NEO4J_AUTH=neo4j/project1phase1
CMD ["sh", "-c", "\
    neo4j-admin set-initial-password project1phase1 || true && \
    neo4j start && \
    sleep 30 && \
    while ! curl -s -I http://localhost:7474 | grep -q \"200 OK\"; do sleep 5; done && \
    python3 /var/lib/neo4j/import/data_loader.py && \
    tail -f /dev/null"]