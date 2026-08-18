import streamlit as st
import mysql.connector
import pandas as pd


# -------------------------------
# SESSION STATE
# -------------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "role" not in st.session_state:
    st.session_state.role = ""

if "branch_id" not in st.session_state:
    st.session_state.branch_id = None

if "username" not in st.session_state:
    st.session_state.username = ""


# -------------------------------
# DATABASE CONNECTION
# -------------------------------
def get_connection():

    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=" ",
        database="sales_management"
    )


# -------------------------------
# LOGIN PAGE
# -------------------------------
if not st.session_state.logged_in:

    st.title("Sales Intelligence Hub")
    st.subheader("Login")

    username = st.text_input("Username")
    password = st.text_input(
        "Password",
        type="password"
    )


    if st.button("Login"):

        mydb = get_connection()

        cursor = mydb.cursor(dictionary=True)


        query = """
        SELECT
            user_id,
            username,
            password,
            branch_id,
            role
        FROM users
        WHERE username=%s
        AND password=%s
        """


        cursor.execute(
            query,
            (username,password)
        )


        user = cursor.fetchone()


        if user:

            st.session_state.logged_in = True
            st.session_state.username = user["username"]
            st.session_state.role = user["role"]
            st.session_state.branch_id = user["branch_id"]

            st.success("Login Successful")

            st.rerun()

        else:

            st.error("Invalid Username or Password")



# -------------------------------
# MAIN APP
# -------------------------------
else:


    mydb = get_connection()


    st.sidebar.write(
        "User:",
        st.session_state.username
    )

    st.sidebar.write(
        "Role:",
        st.session_state.role
    )


    # -------------------------------
    # SIDEBAR MENU
    # -------------------------------

    menu = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "New Sales Entry",
            "Payment Tracking",
            "Analysis Questions",
            "Logout"
        ]
    )
# -------------------------------
# DASHBOARD
# -------------------------------

    if menu == "Dashboard":

        st.title("Sales Dashboard")


    # Role based data view

        if st.session_state.role == "Super Admin":

            sales_query = """
            SELECT
                cs.sale_id,
                cs.branch_id,
                b.branch_name,
                cs.date,
                cs.name,
                cs.mobile_number,
                cs.product_name,
                cs.gross_sales,
                cs.received_amount,
                cs.pending_amount,
                cs.status
            FROM customer_sales cs
            JOIN branches b
            ON cs.branch_id = b.branch_id
            """


        else:

            sales_query = f"""
            SELECT
                cs.sale_id,
                cs.branch_id,
                b.branch_name,
                cs.date,
                cs.name,
                cs.mobile_number,
                cs.product_name,
                cs.gross_sales,
                cs.received_amount,
                cs.pending_amount,
                cs.status
            FROM customer_sales cs
            JOIN branches b
            ON cs.branch_id = b.branch_id
            WHERE cs.branch_id = {st.session_state.branch_id}
            """


        df = pd.read_sql(
            sales_query,
            mydb
        )


        st.subheader("Sales Data")

        st.dataframe(
            df,
            use_container_width=True
        )


        total_sales = df["gross_sales"].sum()
        received = df["received_amount"].sum()
        pending = df["pending_amount"].sum()


        c1,c2,c3 = st.columns(3)

        c1.metric("Total Sales", f"₹{total_sales:,.2f}")
        c2.metric("Received", f"₹{received:,.2f}")
        c3.metric("Pending", f"₹{pending:,.2f}")
# -------------------------------
# NEW SALES ENTRY
# -------------------------------

    elif menu == "New Sales Entry":

        st.title("New Sales Generation")


        branch_df = pd.read_sql(
           "SELECT branch_id, branch_name FROM branches",
            mydb
        )


        with st.form("sales_form"):


            if st.session_state.role == "Super Admin":

                selected_branch = st.selectbox(
                    "Target Branch",
                    branch_df["branch_name"]
                )


            else:

                selected_branch = branch_df[
                   branch_df["branch_id"] ==
                    st.session_state.branch_id
                ]["branch_name"].iloc[0]


                st.write(
                    "Branch:",
                    selected_branch
                )


            student_name = st.text_input(
                "Student Name"
            )


            course = st.selectbox(
                "Select Course",
                [
                    "Data Science Course",
                    "Python Course",
                    "SQL Course",
                    "Machine Learning Course"
                ]
            )


            mobile = st.text_input(
                "Mobile Number"
            )


            joining_date = st.date_input(
                "Joining Date"
            )


            gross_sales = st.number_input(
                "Gross Sales Amount",
                min_value=0
            )


            status = st.selectbox(
                "Initial Order Status",
                [
                    "open",
                    "close"
                ]
            )


            submit = st.form_submit_button(
                "Publish Sale Entry"
            )


            if submit:


                branch_id = int(
                    branch_df[
                        branch_df["branch_name"]
                        == selected_branch
                    ]["branch_id"].iloc[0]
                )


                insert = """

                INSERT INTO customer_sales

                (
                branch_id,
                date,
                name,
                mobile_number,
                product_name,
                gross_sales,
                received_amount,
                status
                )

                VALUES
                (%s,%s,%s,%s,%s,%s,%s,%s)

                """


                values = (

                    branch_id,
                    joining_date,
                    student_name,
                    mobile,
                    course,
                    float(gross_sales),
                    0,
                    status

                )


                cursor = mydb.cursor()

                cursor.execute(
                    insert,
                    values
                )

                mydb.commit()


                st.success(
                    "Sale Entry Published Successfully"
                )



# -------------------------------
# PAYMENT TRACKING
# -------------------------------

    elif menu == "Payment Tracking":


        st.title(
            "Payment Collection"
        )


        if st.session_state.role == "Super Admin":

            payment_query = """
            SELECT
                sale_id,
                name,
                product_name,
            	gross_sales,
            	received_amount,
            	pending_amount
            FROM customer_sales
            WHERE status='open'
            """

        else:

            payment_query = f"""
            SELECT
                sale_id,
                name,
                product_name,
                gross_sales,
                received_amount,
                pending_amount
            FROM customer_sales
            WHERE status='open'
            AND branch_id={st.session_state.branch_id}
            """



        sale_df = pd.read_sql(
            payment_query,
            mydb
        )


        if len(sale_df)==0:

            st.info(
                "No Active Sales"
            )

        else:


            with st.form(
                "payment_form"
            ):


                sale_id = st.selectbox(
                    "Select Active Sale ID",
                    sale_df["sale_id"]
                )


                method = st.selectbox(
                    "Payment Channel",
                    [
                        "UPI",
                        "Cash",
                        "Card",
                        "Bank Transfer"
                    ]
                )


                amount = st.number_input(
                    "Collection Amount",
                    min_value=0
                )


                payment_date = st.date_input(
                    "Payment Date"
                )


                submit_payment = st.form_submit_button(
                    "Apply Payment Allocation"
                )


                if submit_payment:


                    payment_insert = """

                    INSERT INTO payment_splits

                    (
                    sale_id,
                    payment_date,
                    amount_paid,
                    payment_method
                    )

                    VALUES
                    (%s,%s,%s,%s)

                    """


                    cursor = mydb.cursor()


                    cursor.execute(
                        payment_insert,
                        (
                            int(sale_id),
                            payment_date,
                            float(amount),
                            method
                        )
                    )


                    mydb.commit()


                    st.success(
                        "Payment Updated Successfully"
                    )

# -------------------------------
# ANALYSIS QUESTIONS
# -------------------------------

    elif menu == "Analysis Questions":

        st.title(
            "Sales Analysis Questions"
        )


        question = st.selectbox(
            "Select Question",
            [

            "1. Retrieve all records from customer_sales table",
            "2. Retrieve all records from branches table",
            "3. Retrieve all records from payment_splits table",
            "4. Display all sales with status Open",
            "5. Retrieve all sales belonging to Chennai branch",

            "6. Calculate total gross sales across all branches",
            "7. Calculate total received amount across all sales",
            "8. Calculate total pending amount across all sales",
            "9. Count total number of sales per branch",
            "10. Find average gross sales amount",

            "11. Retrieve sales details along with branch name",
            "12. Retrieve sales details along with total payment received",
            "13. Show branch-wise total gross sales",
            "14. Display sales along with payment method used",
            "15. Retrieve sales along with branch admin name",

            "16. Find sales where pending amount is greater than 5000",
            "17. Retrieve top 3 highest gross sales",
            "18. Find branch with highest total gross sales",
            "19. Retrieve monthly sales summary",
            "20. Calculate payment method-wise total collection"

            ]
        )


        execute = st.button(
            "Execute Live Data Transaction"
        )


        if execute:


            if question.startswith("1."):

                query = """
                SELECT * FROM customer_sales;
                """


            elif question.startswith("2."):

                query = """
                SELECT * FROM branches;
                """


            elif question.startswith("3."):

                query = """
                SELECT * FROM payment_splits;
                """


            elif question.startswith("4."):

                query = """
                SELECT *
                FROM customer_sales
                WHERE status='open';
                """


            elif question.startswith("5."):

                query = """
                SELECT cs.*
                FROM customer_sales cs
                JOIN branches b
                ON cs.branch_id=b.branch_id
                WHERE b.branch_name='Chennai';
                """


            elif question.startswith("6."):

                query = """
                SELECT SUM(gross_sales)
                AS Total_Gross_Sales
                FROM customer_sales;
                """


            elif question.startswith("7."):

                query = """
                SELECT SUM(received_amount)
                AS Total_Received
                FROM customer_sales;
                """


            elif question.startswith("8."):

                query = """
                SELECT SUM(pending_amount)
                AS Total_Pending
                FROM customer_sales;
                """


            elif question.startswith("9."):

                query = """
                SELECT
                b.branch_name,
                COUNT(cs.sale_id)
                AS Total_Sales
                FROM customer_sales cs
                JOIN branches b
                ON cs.branch_id=b.branch_id
                GROUP BY b.branch_name;
                """


            elif question.startswith("10."):

                query = """
                SELECT AVG(gross_sales)
                AS Average_Sales
                FROM customer_sales;
                """


            elif question.startswith("11."):

                query = """
                SELECT cs.*,b.branch_name
                FROM customer_sales cs
                JOIN branches b
                ON cs.branch_id=b.branch_id;
                """


            elif question.startswith("12."):

                query = """
                SELECT
                cs.sale_id,
                cs.name,
                SUM(ps.amount_paid)
                AS Total_Paid
                FROM customer_sales cs
                JOIN payment_splits ps
                ON cs.sale_id=ps.sale_id
                GROUP BY cs.sale_id;
                """


            elif question.startswith("13."):

                query = """
                SELECT
                b.branch_name,
                SUM(cs.gross_sales)
                AS Total_Sales
                FROM customer_sales cs
                JOIN branches b
                ON cs.branch_id=b.branch_id
                GROUP BY b.branch_name;
                """


            elif question.startswith("14."):

                query = """
                SELECT
                cs.name,
                ps.payment_method,
                ps.amount_paid
                FROM customer_sales cs
                JOIN payment_splits ps
                ON cs.sale_id=ps.sale_id;
                """


            elif question.startswith("15."):

                query = """
                SELECT
                cs.name,
                b.branch_admin_name
                FROM customer_sales cs
                JOIN branches b
                ON cs.branch_id=b.branch_id;
                """


            elif question.startswith("16."):

                query = """
                SELECT *
                FROM customer_sales
                WHERE pending_amount > 5000;
                """


            elif question.startswith("17."):

                query = """
                SELECT *
                FROM customer_sales
                ORDER BY gross_sales DESC
                LIMIT 3;
                """


            elif question.startswith("18."):

                query = """
                SELECT
                b.branch_name,
                SUM(cs.gross_sales)
                AS Total_Sales
                FROM customer_sales cs
                JOIN branches b
                ON cs.branch_id=b.branch_id
                GROUP BY b.branch_name
                ORDER BY Total_Sales DESC
                LIMIT 1;
                """


            elif question.startswith("19."):

                query = """
                SELECT
                YEAR(date),
                MONTH(date),
                SUM(gross_sales)
                FROM customer_sales
                GROUP BY YEAR(date),MONTH(date);
                """


            elif question.startswith("20."):

                query = """
                SELECT
                payment_method,
                SUM(amount_paid)
                AS Collection
                FROM payment_splits
                GROUP BY payment_method;
                """



            result = pd.read_sql(
                query,
                mydb
            )


            st.dataframe(
                result,
                use_container_width=True
            )



# -------------------------------
# LOGOUT
# -------------------------------

    elif menu == "Logout":

        st.session_state.logged_in = False
        st.session_state.role = ""
        st.session_state.branch_id = None

        st.rerun()
