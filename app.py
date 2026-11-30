
import streamlit as st
import pandas as pd
import plotly.express as px
import database as db

db.create_tables()

st.set_page_config(
    page_title="Garments Store",
    page_icon="👕",
    layout="wide"
)

# PROFESSIONAL CSS
st.markdown("""
<style>

.stApp {
    background-color: #F4F6FA;
}

section[data-testid="stSidebar"] {
    background-color: #14213D;
}

section[data-testid="stSidebar"] * {
    color: white !important;
}

.main-title {
    color: #14213D;
    font-size: 34px;
    font-weight: 800;
}

.subtitle {
    color: #718096;
    font-size: 15px;
}

.metric-card {
    background: white;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #E5E7EB;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.04);
    min-height: 110px;
}

.metric-label {
    color: #64748B;
    font-size: 14px;
}

.metric-value {
    color: #14213D;
    font-size: 27px;
    font-weight: 800;
}

.stButton > button {
    background-color: #D4A64A;
    color: #14213D;
    border-radius: 9px;
    border: none;
    font-weight: bold;
}

.stButton > button:hover {
    background-color: #E7BD68;
    color: #14213D;
}

</style>
""", unsafe_allow_html=True)


# SIDEBAR
st.sidebar.title("👕 Garments Store")
st.sidebar.caption("Smart Store Management")

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Add New Garments",
        "Inventory Management",
        "Sales Management",
        "History",
        "About Project"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Garments Store v1.0")


# DATABASE
garments = db.get_garments()
sales = db.get_sales()

garment_df = pd.DataFrame(
    garments,
    columns=[
        "ID", "Name", "Category", "Size",
        "Color", "Price", "Quantity"
    ]
)

sales_df = pd.DataFrame(
    sales,
    columns=[
        "ID", "Garment ID", "Garment Name",
        "Quantity", "Total Price", "Sale Date"
    ]
)


# DASHBOARD
if page == "Dashboard":

    st.markdown(
        '<div class="main-title">Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Your clothing business at a glance</div>',
        unsafe_allow_html=True
    )

    st.write("")

    total_products = len(garments)
    available_stock = sum(g[6] for g in garments)
    total_revenue = sum(s[4] for s in sales)
    low_stock = sum(1 for g in garments if g[6] <= 5)

    col1, col2, col3, col4 = st.columns(4)

    cards = [
        ("📦 Total Products", total_products),
        ("💰 Total Sales", f"Rs. {total_revenue:,.0f}"),
        ("👕 Available Stock", available_stock),
        ("⚠️ Low Stock Items", low_stock)
    ]

    for col, (label, value) in zip(
        [col1, col2, col3, col4], cards
    ):

        with col:

            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")
    st.divider()

    # SALES CHART
    st.subheader("📊 Sales Analytics")

    if not sales_df.empty:

        chart_df = sales_df.copy()

        chart_df["Sale Date"] = pd.to_datetime(
            chart_df["Sale Date"]
        )

        chart_df["Month"] = chart_df[
            "Sale Date"
        ].dt.strftime("%b %Y")

        monthly_sales = chart_df.groupby(
            "Month"
        )["Total Price"].sum().reset_index()

        fig = px.bar(
            monthly_sales,
            x="Month",
            y="Total Price",
            color="Total Price",
            color_continuous_scale=["#93C5FD", "#14213D"],
            title="Monthly Revenue"
        )

        fig.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            font_color="#14213D"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info("Sales chart will appear after your first sale.")

    # INVENTORY CATEGORY CHART
    st.divider()
    st.subheader("👕 Inventory Overview")

    if not garment_df.empty:

        col1, col2 = st.columns(2)

        with col1:

            category_data = garment_df.groupby(
                "Category"
            )["Quantity"].sum().reset_index()

            fig = px.pie(
                category_data,
                names="Category",
                values="Quantity",
                hole=0.45,
                title="Stock by Category"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with col2:

            stock_data = garment_df[
                ["Name", "Quantity"]
            ]

            fig = px.bar(
                stock_data,
                x="Name",
                y="Quantity",
                title="Product Stock",
                color="Quantity",
                color_continuous_scale="Blues"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    else:

        st.info("Add products to see inventory analytics.")

    # LOW STOCK
    st.divider()
    st.subheader("⚠️ Low Stock Alerts")

    low_df = garment_df[
        garment_df["Quantity"] <= 5
    ]

    if not low_df.empty:

        st.warning(
            f"{len(low_df)} products have low stock!"
        )

        st.dataframe(
            low_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success("All products have sufficient stock!")

    # RECENT SALES
    st.divider()
    st.subheader("🕒 Recent Sales")

    if not sales_df.empty:

        st.dataframe(
            sales_df.head(5),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No recent sales available.")


# ADD GARMENTS
elif page == "Add New Garments":

    st.title("➕ Add New Garments")

    with st.form("add_form"):

        name = st.text_input("Garment Name")

        category = st.selectbox(
            "Category",
            ["Shirts", "T-Shirts", "Jeans",
             "Trousers", "Dresses", "Other"]
        )

        col1, col2 = st.columns(2)

        with col1:
            size = st.selectbox(
                "Size",
                ["S", "M", "L", "XL", "XXL"]
            )

        with col2:
            color = st.text_input("Color")

        price = st.number_input(
            "Price (Rs.)",
            min_value=0.0,
            step=100.0
        )

        quantity = st.number_input(
            "Stock Quantity",
            min_value=0,
            step=1
        )

        submit = st.form_submit_button(
            "Add Garment",
            use_container_width=True
        )

        if submit:

            if name.strip() and color.strip() and price > 0:

                db.add_garment(
                    name.strip(), category, size,
                    color.strip(), price, quantity
                )

                st.success("Garment added successfully!")
                st.rerun()

            else:

                st.error("Please enter valid details.")


# INVENTORY
elif page == "Inventory Management":

    st.title("📦 Inventory Management")

    if garments:

        search = st.text_input("🔍 Search Product")

        filtered = garment_df[
            garment_df["Name"].str.contains(
                search, case=False, na=False
            )
        ]

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("✏️ Edit Product")

        options = {
            f"{g[0]} - {g[1]}": g for g in garments
        }

        selected = st.selectbox(
            "Select Product",
            list(options.keys())
        )

        product = options[selected]

        categories = [
            "Shirts", "T-Shirts", "Jeans",
            "Trousers", "Dresses", "Other"
        ]

        sizes = ["S", "M", "L", "XL", "XXL"]

        with st.form("edit_form"):

            name = st.text_input(
                "Garment Name", value=product[1]
            )

            category = st.selectbox(
                "Category",
                categories,
                index=categories.index(product[2])
                if product[2] in categories else 0
            )

            size = st.selectbox(
                "Size",
                sizes,
                index=sizes.index(product[3])
                if product[3] in sizes else 0
            )

            color = st.text_input(
                "Color", value=product[4]
            )

            price = st.number_input(
                "Price",
                min_value=0.0,
                value=float(product[5])
            )

            quantity = st.number_input(
                "Quantity",
                min_value=0,
                value=int(product[6])
            )

            update = st.form_submit_button(
                "Update Product",
                use_container_width=True
            )

            if update:

                if name.strip() and color.strip() and price > 0:

                    db.update_garment(
                        product[0], name.strip(),
                        category, size, color.strip(),
                        price, quantity
                    )

                    st.success("Product updated!")
                    st.rerun()

                else:

                    st.error("Enter valid product details.")

        st.divider()

        st.subheader("🗑️ Delete Product")

        if st.button("Delete Selected Product"):

            db.delete_garment(product[0])
            st.success("Product deleted!")
            st.rerun()

    else:

        st.info("No products available.")


# SALES
elif page == "Sales Management":

    st.title("💰 Sales Management")

    available = [
        g for g in garments if g[6] > 0
    ]

    if available:

        options = {
            f"{g[1]} | {g[3]} | Stock: {g[6]}": g
            for g in available
        }

        with st.form("sale_form"):

            selected = st.selectbox(
                "Select Garment",
                list(options.keys())
            )

            product = options[selected]

            quantity = st.number_input(
                "Sale Quantity",
                min_value=1,
                max_value=product[6]
            )

            total = product[5] * quantity

            st.metric(
                "Total Amount",
                f"Rs. {total:,.2f}"
            )

            submit = st.form_submit_button(
                "Record Sale",
                use_container_width=True
            )

            if submit:

                success = db.add_sale(
                    product[0], product[1],
                    quantity, total
                )

                if success:

                    st.success("Sale recorded successfully!")
                    st.rerun()

                else:

                    st.error("Insufficient stock!")

    else:

        st.warning("No stock available for sale.")


# HISTORY
elif page == "History":

    st.title("📜 Sales History")

    if not sales_df.empty:

        st.metric(
            "Total Revenue",
            f"Rs. {sales_df['Total Price'].sum():,.2f}"
        )

        st.metric(
            "Total Items Sold",
            int(sales_df["Quantity"].sum())
        )

        st.dataframe(
            sales_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "📥 Download Sales CSV",
            data=sales_df.to_csv(index=False).encode("utf-8"),
            file_name="sales_history.csv",
            mime="text/csv"
        )

    else:

        st.info("No sales history available.")


# ABOUT
elif page == "About Project":

    st.title("ℹ️ About Garments Store")

    st.markdown("""
    ## Garments Store Management System

    A modern clothing store management application.

    ### Features
    - Add New Garments
    - Edit and Delete Products
    - Inventory Management
    - Sales Management
    - Automatic Stock Reduction
    - Low Stock Alerts
    - Sales History
    - Interactive Charts

    ### Technologies
    - Python
    - Streamlit
    - SQLite
    - Pandas
    - Plotly

    **Project Version:** 1.0
    """)
