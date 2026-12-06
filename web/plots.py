import json
import networkx as nx
import plotly.graph_objects as go


def _ids(items):
    return {(i["id"] if isinstance(i, dict) else i) for i in items or []}


def build_figure(tree, route=None):
    nodes = [n for n in tree["nodes"] if route is None or n.get("route_number") == route]
    ids = {n["id"] for n in nodes}
    G = nx.DiGraph()
    G.add_nodes_from(ids)
    for ed in tree["edges"]:
        if ed["source"] in ids and ed["target"] in ids:
            G.add_edge(ed["source"], ed["target"])
    pos = {}
    for d, layer in enumerate(nx.topological_generations(G)):
        for i, nid in enumerate(layer):
            pos[nid] = (i - (len(layer) - 1) / 2, -d)

    roots, avail, unavail = (_ids(tree.get(k)) for k in ("roots", "available_leaves", "unavailable_leaves"))
    cats = {"Cible": ("#2563EB", "circle"), "Réaction": ("#F59E0B", "diamond"),
            "Précurseur disponible": ("#10B981", "circle"), "Précurseur indisponible": ("#EF4444", "circle"),
            "Autre / non classé": ("#94A3B8", "circle")}
    groups = {c: [] for c in cats}
    for n in nodes:
        if n["type"] == "reaction": c = "Réaction"
        elif n["id"] in roots: c = "Cible"
        elif n["id"] in avail: c = "Précurseur disponible"
        elif n["id"] in unavail: c = "Précurseur indisponible"
        else: c = "Autre / non classé"
        groups[c].append(n)

    fig = go.Figure()
    for a, b in G.edges():
        (x0, y0), (x1, y1) = pos[a], pos[b]
        fig.add_annotation(x=x1, y=y1 + .12, ax=x0, ay=y0 - .12, xref="x", yref="y", axref="x", ayref="y",
                           showarrow=True, arrowhead=2, arrowwidth=1.3, arrowcolor="#94A3B8")
    for c, ns in groups.items():
        if not ns:
            continue
        color, symbol = cats[c]
        fig.add_trace(go.Scatter(
            x=[pos[n["id"]][0] for n in ns], y=[pos[n["id"]][1] for n in ns],
            mode="markers+text", name=c,
            marker=dict(size=26, color=color, symbol=symbol, line=dict(width=2, color="white")),
            text=["R" if n["type"] == "reaction" else (n["smiles"] if len(n["smiles"]) <= 16 else n["smiles"][:14] + "…") for n in ns],
            textposition="bottom center", textfont=dict(size=10, color="#102A43"),
            hovertext=[f"{n['smiles']}<br>Type : {n['type']}" for n in ns], hoverinfo="text"))
    fig.update_layout(height=520, plot_bgcolor="white", paper_bgcolor="white", dragmode="pan",
                      margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.05),
                      xaxis=dict(visible=False), yaxis=dict(visible=False))
    return json.loads(fig.to_json())