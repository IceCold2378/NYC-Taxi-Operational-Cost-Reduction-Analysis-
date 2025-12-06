from neo4j import GraphDatabase

class Interface:
    def __init__(self, uri, user, password):
        self._driver = GraphDatabase.driver(uri, auth=(user, password), encrypted=False)
        self._driver.verify_connectivity()

    def close(self):
        self._driver.close()

    def bfs(self, source_location, destination_locations):
        with self._driver.session() as session:

            empty_result = [{'path': []}]
            
            try:
                destinations = [destination_locations] if isinstance(destination_locations, int) else list(destination_locations)
                
                node_check = session.run(
                    """
                    UNWIND $locations AS location
                    MATCH (n:Location {name: location})
                    RETURN count(n) AS count
                    """, {"locations": [source_location] + destinations}
                ).single()["count"]
                
                if node_check != len(destinations) + 1:
                    return empty_result
                
                session.run("CALL gds.graph.drop('bfs_projection', false)")
                
                session.run(
                    """
                    CALL gds.graph.project(
                        'bfs_projection',
                        'Location',
                        'TRIP',
                        {nodeProperties: 'name'}
                    )
                    """
                )
                
                node_ids = session.run(
                    """
                    UNWIND $locations AS location
                    MATCH (n:Location {name: location})
                    RETURN collect(id(n)) AS ids
                    """, {"locations": [source_location] + destinations}
                ).single()
                
                if not node_ids or len(node_ids["ids"]) != len(destinations) + 1:
                    return empty_result
                    
                source_id = node_ids["ids"][0]
                destination_ids = node_ids["ids"][1:]
                
                bfs_result = session.run(
                    """
                    CALL gds.bfs.stream(
                        'bfs_projection',
                        {
                            sourceNode: $source_id,
                            targetNodes: $destination_ids,
                            maxDepth: 1000
                        }
                    )
                    YIELD path
                    RETURN [n in nodes(path) | {name: n.name}] AS path
                    LIMIT 1
                    """, {
                        "source_id": source_id,
                        "destination_ids": destination_ids
                    }
                )
                
                record = bfs_result.single()
                if record and record["path"]:
                    return [{'path': record["path"]}]
                
                return empty_result
                
            except Exception as error_msg:
                print(f"Error: {str(error_msg)}")
                return empty_result
            finally:
                try:
                    session.run("CALL gds.graph.drop('bfs_projection', false)")
                except Exception as cleanup_error:
                    print(f"Cleanup Error: {str(cleanup_error)}")
    def pagerank(self, max_iterations, weight_property):
        with self._driver.session() as session:
            # Create graph projection with specific configuration
            session.run("""
                CALL gds.graph.project(
                        'pagerank_graph',
                        'Location',
                        {
                            TRIP: {
                                    type: 'TRIP',
                                    orientation: 'NATURAL',
                                    properties: ['distance', 'fare']
                                }
                        }
                )""")
            
            try:
                # Run PageRank with specific parameters to match tester
                result = session.run("""
                    CALL gds.pageRank.stream('pagerank_graph', {
                        maxIterations: $iterations,
                        dampingFactor: 0.85,
                        relationshipWeightProperty: $weight_prop
                    })
                    YIELD nodeId, score
                    RETURN gds.util.asNode(nodeId).name AS name, score
                    ORDER BY score DESC
                    """, {
                        "iterations": max_iterations,
                        "weight_prop": weight_property
                    })
                res =[{'name': record['name'], 'score': record['score']} for record in result]
                if not res:
                    return(None, None)
                # Return formatted results
                return (res[0], res[-1]) 
                
            finally:
                session.run("CALL gds.graph.drop('pagerank_graph')")