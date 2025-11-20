from typing import Optional
import pandas as pd
import altair as alt
import numpy as np

# Altair default renderer config if desired (keeps consistent look)
alt.data_transformers.disable_max_rows()  # allow large datasets; streamlit may limit viewers

def create_line_chart(df: pd.DataFrame, height: int = 400) -> alt.Chart:
    df1 = df.copy()
    df1["travel_date"] = pd.to_datetime(df1["travel_date"])
    data = df1.groupby("travel_date", as_index=False)[["trips_count", "passenger_count"]].sum().sort_values("travel_date")
    columns = ["travel_date", "trips_count", "passenger_count"]

    # Transform to long format so we can draw two lines and one legend
    source = data.melt(id_vars=["travel_date"], value_vars=["trips_count", "passenger_count"],
                     var_name="category", value_name="y")
    # Create a selection that chooses the nearest point & selects based on x-value
    nearest = alt.selection_point(nearest=True, on="pointerover",
                                fields=["travel_date"], empty=False)

    # The basic line
    line = alt.Chart(source).mark_line(interpolate="basis").encode(
        x="travel_date:T",
        y="y:Q",
        color="category:N"
    )
    when_near = alt.when(nearest)

    # Draw points on the line, and highlight based on selection
    points = line.mark_point().encode(
        opacity=when_near.then(alt.value(1)).otherwise(alt.value(0))
    )

    # Draw a rule at the location of the selection
    rules = alt.Chart(source).transform_pivot(
        "category",
        value="y",
        groupby=["travel_date"]
    ).mark_rule(color="gray").encode(
        x="travel_date:T",
        opacity=when_near.then(alt.value(0.3)).otherwise(alt.value(0)),
        tooltip=[
        alt.Tooltip("travel_date:T", title="Date"),
        alt.Tooltip("trips_count:Q", title="Trips Count"),
        alt.Tooltip("passenger_count:Q", title="Passenger Count")
    ],
    ).add_params(nearest)


    # Put the five layers into a chart and bind the data
    chart = alt.layer(
            line, points, rules
        ).properties(
            width=600, height=300
        )
    return chart