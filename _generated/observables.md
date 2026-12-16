| Observable | Definition |
|---|---|
| `mean_degree` | mean degree 2m/n |
| `degree_cv` | coefficient of variation of the degree (s.d. / mean) |
| `max_degree_frac` | largest degree / (n - 1) |
| `degree_assortativity` | Pearson correlation of degrees at the two ends of an edge |
| `mean_core_number` | mean over nodes of the core number (largest k such that the node belongs to the k-core) |
| `transitivity` | 3 x triangles / connected triples |
| `avg_local_clustering` | mean local clustering coefficient (nodes of degree < 2 count as 0) |
| `deg_clust_corr` | Pearson correlation between node degree and local clustering |
| `mean_edge_jaccard` | mean over edges (u, v) of |N(u) & N(v)| / |N(u) | N(v)| |
| `modularity` | modularity of the Louvain partition |
| `community_size_cv` | coefficient of variation of Louvain community sizes |
| `avg_path_length` | mean shortest-path length (BFS from up to 200 random sources) |
| `eff_diameter_90` | effective diameter: distance within which 90 % of the same node pairs lie, linearly interpolated between integer hops |
| `spectral_radius_ratio` | largest adjacency eigenvalue / mean degree |
| `four_point_delta` | mean Gromov four-point delta over 2000 random node quadruples (hops) |

: The 15 observables, computed on the largest connected component of every network. {#tbl-observables}
