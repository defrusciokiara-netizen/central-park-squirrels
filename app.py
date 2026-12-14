"""
Kiara DeFruscio CS230 -5
Final Project: Central Park Squirrel Data Analysis
DataSet: Central Park Squirrel Census 2018

This project is a Streamlit web application that allows users to explore the Central Park Squirrel Census 2018 dataset. 
The app provides insights into squirrel demographics, behaviors, and locations within Central Park. 
Users can filter the data by age and fur color, visualize the distribution of fur colors and behaviors, and view an interactive map of squirrel sightings.

Streamlit URL:
AI Tools: OpenAI ChatGPT



"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import pydeck as pdk


#reusable age filter function
def filter_age(data, age= "All Ages"):
    """
    This function filters the input DataFrame based on the selected age for all pages except the home page.
    """
    if age == "All Ages":
        return data
    else:
        return data[data["age"] == age]
    ## IDENTIFY & EXPLAIN: for example, if the user selects "Adult", the function will return a DataFrame of the bar chart, pie chart, or map that only includes squirrels that are adults. 
    # If the user selects "Juvenile", the function will return a DataFrame that only includes squirrels that are juveniles. 
    # If the user does not select "Adult" or "Juvinial" than "All Ages"is the default and, the function will return the original DataFrame without any filtering.
st.title("Central Park Squirrel Data Analysis")


df = pd.read_csv("central_park_squirrels_2018.csv")

#home page content
def home():
    st.image("images/CP_Squirrel.webp", use_container_width=True)
    st.subheader("About the Central Park Squirrels")
    st.write("Central Park is home to a large population of Eastern Gray Squirrels. This app allows you to explore various aspects of these squirrels, including their demographics, behaviors, and locations within the park.")
    st.caption("Data Source: [Central Park Squirrel Census 2018]")
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True, height=200):
            st.markdown("## 📊")
            st.markdown("**Demographics**")
            st.write("Explore squirrel ages and fur colors.")

    with col2:
        with st.container(border=True, height=200):
            st.markdown("## 🐿️")
            st.markdown("**Behavior**")
            st.write("Discover how squirrels respond to humans.")

    with col3:
        with st.container(border=True, height=200):
            st.markdown("## 📍")
            st.markdown("**Squirrel Map**")
            st.write("Explore where squirrels are commonly spotted.")
    st.caption("Use the navigation menu on the left to begin exploring.")


#bar chart for fur color distribution
def demographics():
    st.header("Squirrel Demographics")
    age = st.selectbox("Select squirrel age:", ["All Ages", "Adult", "Juvenile"])
    filtered_df = filter_age(df, age)
    fur_colors = {
         "Gray": "#92979B",
         "Cinnamon": "#B57945",
         "Black": "#252525"
         }
    fur_counts = filtered_df["primary_fur_color"].value_counts() ### The fur_colors dictionary maps the fur color names to their corresponding hex color codes for visualization purposes. ## for example: "Gray" maps to "#92979B" on the bar chart, This allows the bar chart to display bars in colors that represent the actual fur colors of the squirrels.

    if fur_counts.empty:
        st.warning("No fur color data is available for the selected age group.")    
        st.stop()

    fig, ax = plt.subplots()
    bar_colors = []
    for color in fur_counts.index:
        bar_colors.append(fur_colors[color])

    fur_counts.plot(kind="bar", ax=ax, figsize=(12, 6), color=bar_colors)
    ax.set_title("Squirrel Fur Color by Age", fontsize=16)
    ax.set_xlabel("Fur Color", fontsize=12)
    ax.set_ylabel("Squirrel Count", fontsize=12)
    ax.tick_params(axis="x", labelrotation=0)
    ax.bar_label(ax.containers[0], padding=5)
    ax.set_ylim(0, fur_counts.max() * 1.15)
    st.pyplot(fig)

    most_common_fur_color = fur_counts.idxmax()
    highest_count = fur_counts.max()
    total_fur_count = fur_counts.sum()
    percentage = (highest_count / total_fur_count) * 100
    st.write(f"{most_common_fur_color} is the most common fur color, accounting for {percentage:.1f}% of squirrels with a recorded fur color in the selected age group.")


#pie chart for behavior distribution
def behavior():
    st.header("Squirrel Behavior")
    age = st.selectbox("Select squirrel age:", ["All Ages", "Adult", "Juvenile"])
    filtered_df = filter_age(df, age)
    approaches_count = filtered_df["approaches"].sum()
    indifferent_count = filtered_df["indifferent"].sum()
    runs_from_count = filtered_df["runs_from"].sum()

    behavior_counts = [approaches_count, indifferent_count, runs_from_count]
    behavior_labels = ["Approaches", "Indifferent", "Runs From"]
    if sum(behavior_counts) == 0:
        st.warning("No behavior data is available for the selected age group.")
        st.stop()
    fig2, ax2 = plt.subplots(figsize=(4, 3))
    behavior_colors = ["#A8BE91", "#527B50", "#B57945"]
    ax2.pie(behavior_counts, labels=behavior_labels, autopct='%1.1f%%', colors=behavior_colors, startangle=90, wedgeprops={"edgecolor": "black", "linewidth": 1})
    ax2.set_title("Squirrel Responses to Humans", fontsize=14)
    st.pyplot(fig2, use_container_width=False)
            
    highest_behavior_count = max(behavior_counts)
    highest_behavior_index = behavior_counts.index(highest_behavior_count)
    most_common_behavior = behavior_labels[highest_behavior_index]

    st.write(f"The most common behavior for {age} squirrels is: {most_common_behavior} with {highest_behavior_count} occurrences.")
    st.caption("Squirrels may have more than one recorded behavior. Percentages represent the distribution of recorded responses, not individual squirrels.")


#interactive map of squirrel locations
def squirrel_map():
    st.header("Squirrel Locations in Central Park")
    age = st.selectbox("Select squirrel age:", ["All Ages", "Adult", "Juvenile"])
    def get_coordinates(row):
        """
        This function converts coordinate strings into Latitude and Longitude floats.
        """
        if pd.notnull(row["lat_long"]):
            coordinate = row["lat_long"] #this is a string in the format "POINT (longitude latitude)"
            coordinate = coordinate.replace("POINT (", "") #remove the "POINT (" prefix
            coordinate = coordinate.replace(")", "") #remove the ")" suffix
            coordinate = coordinate.split(" ") #split the string into a list of [longitude, latitude]
            latitude = float(coordinate[1]) #convert the latitude string to a float
            longitude = float(coordinate[0]) #convert the longitude string to a float
            return latitude, longitude
        else:
            return None, None #return None for both latitude and longitude if lat_long has missing values
    df[["latitude", "longitude"]] = df.apply(get_coordinates, axis=1, result_type="expand")

    map_df = df.dropna(subset=["latitude", "longitude"])
    view_state = pdk.ViewState(
        latitude=40.78,
        longitude=-73.97,
        zoom=12
    )
    selected_colors = st.multiselect("Select fur colors to display on the map:", df["primary_fur_color"].dropna().unique())
    selected_location = st.radio(
    "Select sighting location:",
    ["All Locations", "Ground Plane", "Above Ground"],
    horizontal=True
)
    map_df = filter_age(map_df, age)
    if selected_colors:
        map_df = map_df[map_df["primary_fur_color"].isin(selected_colors)]
    if selected_location != "All Locations":
         map_df = map_df[map_df["location"] == selected_location]

    
    squirrel_icon = {
        "url": "https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f43f.png",
        "width": 72,
        "height": 72,
        "anchorY": 36
    }
    map_df["icon"] = [squirrel_icon] * len(map_df)
    layer = pdk.Layer(
        "IconLayer",
        data=map_df,
        get_icon="icon",
        get_position=["longitude", "latitude"],
        get_size=15,
        pickable=True
    )
    deck = pdk.Deck(
    layers=[layer],
    initial_view_state=view_state,
    tooltip={
        "html": "<b>Squirrel Sighting</b><br>Age: {age}<br>Fur Color: {primary_fur_color}<br>Location: {location}",
        "style": {
            "backgroundColor": "#243B2B",
            "color": "white"
        }
    }
)
    
    st.pydeck_chart(deck, height=670, use_container_width=True)
    hectare_counts = map_df["hectare"].value_counts()
    if not hectare_counts.empty:
        most_common_hectare = hectare_counts.idxmax()
        highest_hectare_count = hectare_counts.max()
        manual_highest_count = 0
        for count in hectare_counts:
            if count > manual_highest_count:
                manual_highest_count = count
        if manual_highest_count == highest_hectare_count:
                 st.caption("The manual count matches the Pandas count.")
        else:
            st.caption("The manual count does not match the Pandas count.")
        st.write(f"There are {len(map_df)} squirrel sightings that match the selected filters.")
        st.write(f"The section with the most squirrels for the selected filters is: {most_common_hectare} with {manual_highest_count} squirrels.")
    else:
        st.write("No squirrels found for the selected age and fur colors.")

#sidebar navigation menu
navigation = st.navigation({
    "Squirrel Navigation": [
        st.Page(home, title="Home", icon=":material/home:", default=True),
        st.Page(demographics, title="Demographics", icon=":material/bar_chart:"),
        st.Page(behavior, title="Behavior", icon=":material/pie_chart:"),
        st.Page(squirrel_map, title="Squirrel Map", icon=":material/map:")
    ]
})

navigation.run()