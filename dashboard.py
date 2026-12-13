import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Superstore", page_icon=":bar_chart:", layout="wide")

st.title(":bar_chart: Sample Superstore EDA")
st.info("Please select a region, state, or city.")

# Read data from csv file
data = pd.read_csv("https://raw.githubusercontent.com/riodev1310/rio_datasets/refs/heads/main/Sample-Superstore.csv")

# Create side bar
st.sidebar.header("Filter data: ")

# Create your Region
region = st.sidebar.multiselect("Region",options=["All data"] + list(data["Region"].unique()))

if not region:
    data2 = data.copy()
elif "All data" in region:
    data2 = data.copy()
else:
    # Create separate dataset for region
    data2 = data[data["Region"].isin(region)]

# Sidebar chọn state
state = st.sidebar.multiselect("State Selection", options = data2["State"].unique())
if state:
    data2 = data2[data2["State"].isin(state)]

# Sidebar chọn city
city = st.sidebar.multiselect("City Selection", options = data2["City"].unique())

if city:
    data2 = data2[data2["City"].isin(city)]

col1, col2 = st.columns((2))

#=============================
#Plot
#=============================

# Column chart

#=============================
#Plot Doanh thu theo Category
#=============================
with col1:
    if region or state or city:
        st.subheader("Revenue By Category")
        revenue_by_category = data2.groupby(by=["Category"],as_index = False)["Sales"].sum()

        fig, ax = plt.subplots()
        # ax.bar(revenue_by_category.index,revenue_by_category)
        plt.bar(revenue_by_category["Category"],revenue_by_category["Sales"])
        st.pyplot(fig)

#=====================================
#Pie plot % by region
# Plot only by region or city or state
#Priority: City > State > Region
# If choose city, plot city
#=====================================
    
with col2:
    
    if city:
        group_col = "City"
        title = "Sales percentage by city"

    elif state:
        group_col = "State"
        title = "Sales percentage by state"

    elif region:
        group_col = "Region"
        title = "Sales percentage by region"

    else:
        group_col = None

    if group_col:
        st.subheader(title)

        # data2 = filter by region/city.state
        revenue_by_location = (data2.groupby(group_col, as_index=False)["Sales"]).sum()
        revenue_by_location = revenue_by_location.sort_values("Sales", ascending=False)

        fig, ax = plt.subplots()

        ax.pie(revenue_by_location["Sales"],labels=revenue_by_location[group_col],autopct="%1.1f%%")

        st.pyplot(fig)
    
#============================================
#Plot = seaborn
#============================================
# ==========================
# City > State > Region
# ==========================
if region or state or city:
    # Create selection - button
    compare_col = st.radio("Compare Level", ["Region", "State", "City"], horizontal=True)
    selected = {"Region": region, "State": state, "City": city}[compare_col]
    selected_items = [x for x in selected if x != "All data"]
    
    compare_mode = st.checkbox(f"Compare by {compare_col}", value=False)
    chart_type = st.radio("View", ["Grouped Bars", "Split Charts"], horizontal=True)
    
    
    def top10_sales(df):
        return df.groupby("Product Name")["Sales"].sum().nlargest(10)
    
    # Shorten name of product to fit plot size
    def short(name, n=45):
        return name if len(name) <= n else name[:n - 3] + "..."
    
    # Use to show_text (Product+Sumsale) top 10 (1=>10 1st value)
    def show_text(title, top10):
        lines = []
        for i, (name, sales) in enumerate(top10.items(), 1):
            lines.append(f"{i}. {name}: {sales:,.2f}")
        st.text("\n".join([title] + lines))
    
    # plot top 10 single selection
    def plot_single(df, title):
        top10 = top10_sales(df)
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.barh([short(p) for p in top10.index], top10.values)
        ax.invert_yaxis()  # = ascending = False
        ax.set_title(title)
        ax.set_xlabel("Sales")
        plt.tight_layout()
        st.pyplot(fig)
        show_text(title, top10)
    
    
    comparing = compare_mode and len(selected_items) >= 2
    if compare_mode and not comparing:
        st.warning(f"Select min 2 {compare_col} in sidebar to compare.")
    
    if comparing and chart_type == "Grouped Bars":
        # Top 10 in selected
        top10_multi = data2[data2[compare_col].isin(selected_items)]
        total = top10_sales(top10_multi)
    
        table = top10_multi[top10_multi["Product Name"].isin(total.index)]
        table = table.pivot_table(index="Product Name", columns=compare_col,values="Sales",aggfunc="sum", fill_value=0)
        table = table.reindex(index=total.index, columns=selected_items, fill_value=0)
    
        fig, ax = plt.subplots(figsize=(12, 8))
        table.rename(index=short).plot.barh(ax=ax, width=0.8)
       
        ax.invert_yaxis()
        ax.set_title(f"Top 10 Products by {compare_col}")
        ax.set_xlabel("Sales")
        ax.set_ylabel("")
        plt.tight_layout()
        st.pyplot(fig)

        #Show text top_10
        st.subheader("Top 10 Products")
        
        for i, (name, sales) in enumerate(total.items(), 1):
            detail = ""
            for item in selected_items:
                detail += f"{item}: {table.loc[name, item]}"
            st.text(f"{i}. {name}: {sales}\n   {detail}")
    
    elif comparing:
        for item in selected_items:
            plot_single(data2[data2[compare_col] == item], f"Top 10 Products - {item}")
    
    else:
        plot_single(data2, "Top 10 Products")
