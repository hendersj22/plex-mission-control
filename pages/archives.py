import dash
from dash import html, dcc, callback, Output, Input, State, ctx
import dash_bootstrap_components as dbc
from diskcache import Cache

dash.register_page(__name__, path='/archives')

# Connect to our existing library cache
reason_library = Cache(".smeagol_library")

def layout():
    return dbc.Container([
        html.H1("Smeagol Archives", className="mt-4 mb-2"),
        html.P("A searchable history of every AI blurb generated for your library.", className="mb-4"),
        
        # Search Bar
        dbc.Input(id="search-archives", placeholder="Search by movie title...", type="text", className="mb-4"),
        
        # Results Container
        dcc.Loading(
            html.Div(id="archives-content"),
            type="dot"
        )

        # Inside your update_archives loop...

    ], fluid=True)

@callback(
    Output("archives-content", "children"),
    Input("search-archives", "value")
)
def update_archives(search_term):
    # 1. Get all titles from cache
    # In diskcache, you just call list() on the cache object itself
    all_titles = sorted(list(reason_library))
    
    if not all_titles:
        return html.P("No blurbs generated yet. Go to Recommendations to start your collection!", 
                       className="text-center mt-5")

    # 2. Filter titles based on search
    if search_term:
        filtered_titles = [t for t in all_titles if search_term.lower() in t.lower()]
    else:
        filtered_titles = all_titles

    if not filtered_titles:
        return html.P(f"No results for '{search_term}'", className="text-center mt-5")

    # 3. Build the Accordion
    accordion_items = []
    # Inside your update_archives loop...
    for title in filtered_titles:
        reasons = reason_library.get(title, [])
        
        # Create a list group where each item has an 'X' button
       # RIGHT: id={'type': 'delete-blurb', 'index': f"{title}|{i}"}

        reason_items = []
        for i, r in enumerate(reasons):
            reason_items.append(
                dbc.ListGroupItem([
                    html.Div([
                        html.Span(r, className="small flex-grow-1"),
                        dbc.Button(
                            "×", 
                            # Use a unique string/number for the index, NOT the 'ALL' object
                            id={'type': 'delete-blurb', 'index': f"{title}|{i}"}, 
                            size="sm", 
                            color="link", 
                            className="text-primary p-0 ms-2 text-decoration-none",
                            style={"fontSize": "1.2rem", "lineHeight": "1"}
                        )
                    ], className="d-flex align-items-center justify-content-between")
                ], className="border-0 bg-transparent py-2")
            )
        
        # (Rest of your accordion logic...)
        
        # Create a list group for the reasons inside the accordion
        reason_list = dbc.ListGroup(
            reason_items,
            flush=True
        )
        
        accordion_items.append(
            dbc.AccordionItem(
                reason_list,
                title=f"{title} ({len(reasons)} variations)",
                item_id=title
            )
        )

    return dbc.Accordion(
        accordion_items,
        start_collapsed=True,
        flush=True, # Minimalist look
        className="shadow-sm"
    )

from dash import ctx

from dash import ALL # Import the wildcard selector

# ... (Keep your update_archives function exactly as it is) ...

@callback(
    Output("search-archives", "value"),
    # Use ALL here. This tells Dash: "Listen to any button with this type"
    Input({'type': 'delete-blurb', 'index': ALL}, 'n_clicks'), 
    State("search-archives", "value"),
    prevent_initial_call=True
)
def delete_reason(n_clicks, current_search):
    # n_clicks becomes a list of clicks for every button of this type
    if not any(n_clicks):
        return dash.no_update

    # 1. Figure out WHICH button in the list was clicked
    triggered_id = ctx.triggered_id['index']
    title, index = triggered_id.split('|')
    index = int(index)

    # 2. Update the Cache
    reasons = reason_library.get(title, [])
    if 0 <= index < len(reasons):
        del reasons[index] # Remove the bad blurb
        
        if not reasons:
            # If no blurbs left, delete the whole movie entry
            reason_library.delete(title)
        else:
            # Otherwise, save the shortened list back
            reason_library.set(title, reasons)

    # Returning current_search triggers the display callback to refresh
    return current_search