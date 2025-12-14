from flask import Flask, jsonify ,render_template , request , redirect , url_for , flash
import pyodbc

app = Flask(__name__)

# 🔹 Database connection function with error handling
def get_db_connection():
    try:
        conn = pyodbc.connect(
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=localhost;"
            "DATABASE=tourism;"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )
        print("kiro")
        return conn
    except pyodbc.Error as e:
        return None, str(e)



@app.route("/check-db")
def check_database():
    conn, error = get_db_connection()

    if error:
        return jsonify({
            "status": "error",
            "message": "Database connection failed",
            "details": error
        }), 500

    conn.close()
    return jsonify({
        "status": "success",
        "message": "Database connected successfully"
    })

# =========================
# home page
# =========================
@app.route("/")
def index():
    return render_template("index.html")

# @app.route("/view_customers")
# def Customers():
#     return render_template ("view_Customers.html")

# @app.route("/Staff")
# def Staff():
#     return "Student added"

@app.route("/TouristDestination")
def TouristDestination():
    return "Students list"


# =========================
# show all customers
# =========================
@app.route("/view_customers", methods=["GET"])
def view_customers():
    try:
        # Get search query if any
        search_query = request.args.get("search", "").strip()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if search_query:
            # Search by name or SSN
            cursor.execute("""
                SELECT * FROM Customers 
                WHERE C_Name LIKE ? OR C_SSN LIKE ? 
                ORDER BY C_ID DESC
            """, (f'%{search_query}%', f'%{search_query}%'))
        else:
            # Get all customers
            cursor.execute("SELECT * FROM Customers ORDER BY C_ID DESC")
        
        customers = cursor.fetchall()
        
        # Convert rows to list of dictionaries for template
        customers_list = []
        if customers:
            columns = [column[0] for column in cursor.description]
            for row in customers:
                customers_list.append(dict(zip(columns, row)))
        
        cursor.close()
        conn.close()
        
        message = request.args.get("message", "")
        message_type = request.args.get("message_type", "")
        
        return render_template("view_customers.html", 
                             customers=customers_list,
                             search_query=search_query,
                             message=message,
                             message_type=message_type)
    
    except Exception as e:
        return render_template("view_customers.html",
                             customers=[],
                             message=f"Error loading customers: {str(e)}",
                             message_type="error")
# =========================
# add customers
# =========================
@app.route("/add_customer", methods=["GET", "POST"])
def add_customer():
    # 🔹 GET → return HTML page
    if request.method == "GET":
        return render_template("add_customer.html", message=None)
    
    # 🔹 POST → save data and return same page with success message
    if request.method == "POST":
        # Get all the form data matching your table structure
        c_ssn = request.form.get("c_ssn")
        c_name = request.form.get("c_name")
        nationality = request.form.get("nationality")
        c_socialstatus = request.form.get("c_socialstatus")
        c_dateofbirth = request.form.get("c_dateofbirth")
        c_passportnumber = request.form.get("c_passportnumber")
        c_gender = request.form.get("c_gender")
        c_healthstatus = request.form.get("c_healthstatus")
        c_email = request.form.get("c_email")
        city = request.form.get("city")
        country = request.form.get("country")
        
        try:
            # Get database connection
            conn = get_db_connection()
            if conn is None:
                return render_template("add_customer.html", 
                                     message="Error: Could not connect to database",
                                     message_type="error",
                                     form_data=request.form)
            
            cursor = conn.cursor()
            
            # 1. Check if SSN already exists
            cursor.execute("SELECT C_ID FROM Customers WHERE C_SSN = ?", (c_ssn,))
            existing_ssn = cursor.fetchone()
            
            if existing_ssn:
                cursor.close()
                conn.close()
                return render_template("add_customer.html", 
                                     message=f"Error: Customer with SSN '{c_ssn}' already exists!",
                                     message_type="error",
                                     form_data=request.form)
            
            # 2. Check if email already exists (if email is provided)
            if c_email:
                cursor.execute("SELECT C_ID FROM Customers WHERE C_Email = ?", (c_email,))
                existing_email = cursor.fetchone()
                
                if existing_email:
                    cursor.close()
                    conn.close()
                    return render_template("add_customer.html", 
                                         message=f"Error: Customer with email '{c_email}' already exists!",
                                         message_type="error",
                                         form_data=request.form)
            
            # 3. Check if passport number already exists (if provided)
            if c_passportnumber:
                cursor.execute("SELECT C_ID FROM Customers WHERE C_PassportNumber = ?", (c_passportnumber,))
                existing_passport = cursor.fetchone()
                
                if existing_passport:
                    cursor.close()
                    conn.close()
                    return render_template("add_customer.html", 
                                         message=f"Error: Customer with passport number '{c_passportnumber}' already exists!",
                                         message_type="error",
                                         form_data=request.form)
            
            # 4. Get the last C_ID from the Customers table
            cursor.execute("SELECT MAX(C_ID) FROM Customers")
            result = cursor.fetchone()
            
            # If there are no records yet, start with 1, otherwise add 1 to the max
            if result[0] is None:
                new_c_id = 1
            else:
                new_c_id = result[0] + 1
            
            # 5. Insert the new customer
            cursor.execute("""
                INSERT INTO Customers 
                (C_ID, C_SSN, C_Name, Nationality, C_SocialStatus, C_DateOfBirth, 
                 C_PassportNumber, C_Gender, C_HealthStatus, C_Email, City, Country) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                new_c_id, c_ssn, c_name, nationality, c_socialstatus, c_dateofbirth,
                c_passportnumber, c_gender, c_healthstatus, c_email, city, country
            ))
            
            conn.commit()
            
            # Close connection
            cursor.close()
            conn.close()
            
            # Render the same page with success message
            success_message = f"✅ Customer '{c_name}' added successfully! Customer ID: {new_c_id}"
            return render_template("add_customer.html", 
                                 message=success_message, 
                                 message_type="success")
            
        except pyodbc.Error as e:
            # Handle specific database errors
            error_msg = str(e)
            
            # Check for specific error messages
            if "PRIMARY KEY" in error_msg or "unique" in error_msg.lower():
                return render_template("add_customer.html", 
                                     message="Error: Duplicate data detected. SSN might already exist.",
                                     message_type="error",
                                     form_data=request.form)
            elif "foreign key" in error_msg.lower():
                return render_template("add_customer.html", 
                                     message="Error: Invalid reference data.",
                                     message_type="error",
                                     form_data=request.form)
            elif "cannot insert NULL" in error_msg or "NOT NULL" in error_msg:
                return render_template("add_customer.html", 
                                     message="Error: Required fields cannot be empty.",
                                     message_type="error",
                                     form_data=request.form)
            else:
                return render_template("add_customer.html", 
                                     message=f"Database Error: {error_msg}",
                                     message_type="error",
                                     form_data=request.form)
            
        except Exception as e:
            # Handle any other errors
            error_msg = str(e)
            if "duplicate" in error_msg.lower() or "already exists" in error_msg.lower():
                return render_template("add_customer.html", 
                                     message="Error: Customer with this information already exists.",
                                     message_type="error",
                                     form_data=request.form)
            else:
                return render_template("add_customer.html", 
                                     message=f"Error: {error_msg}",
                                     message_type="error",
                                     form_data=request.form)


# =========================
# update customer customers
# =========================
# UPDATE CUSTOMER - Direct to edit form
# UPDATE CUSTOMER - Direct to edit form
@app.route("/update_customer", methods=["GET", "POST"])
def update_customer():
    # GET request - Show edit form with customer data
    if request.method == "GET":
        ssn = request.args.get("ssn")
        
        if not ssn:
            return redirect(url_for('view_customers', 
                                  message="No SSN provided",
                                  message_type="error"))
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Get customer data
            cursor.execute("SELECT * FROM Customers WHERE C_SSN = ?", (ssn,))
            customer = cursor.fetchone()
            
            if customer:
                # Get column names correctly
                columns = ['C_ID', 'C_SSN', 'C_Name', 'Nationality', 'C_SocialStatus', 
                          'C_DateOfBirth', 'C_PassportNumber', 'C_Gender', 
                          'C_HealthStatus', 'C_Email', 'City', 'Country']
                customer_dict = dict(zip(columns, customer))
            else:
                customer_dict = None
            
            cursor.close()
            conn.close()
            
            if customer_dict:
                return render_template("update_customer.html", 
                                     customer_data=customer_dict,
                                     message=None)
            else:
                return redirect(url_for('view_customers',
                                      message=f"No customer found with SSN: {ssn}",
                                      message_type="error"))
        
        except Exception as e:
            return redirect(url_for('view_customers',
                                  message=f"Error: {str(e)}",
                                  message_type="error"))
    
    # POST request - Process the update
    elif request.method == "POST":
        try:
            c_ssn = request.form.get("c_ssn")
            c_name = request.form.get("c_name")
            nationality = request.form.get("nationality")
            c_socialstatus = request.form.get("c_socialstatus")
            c_dateofbirth = request.form.get("c_dateofbirth")
            c_passportnumber = request.form.get("c_passportnumber")
            c_gender = request.form.get("c_gender")
            c_healthstatus = request.form.get("c_healthstatus")
            c_email = request.form.get("c_email")
            city = request.form.get("city")
            country = request.form.get("country")
            
            if not c_ssn or not c_name:
                # Get customer data to show in form again
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM Customers WHERE C_SSN = ?", (c_ssn,))
                customer = cursor.fetchone()
                
                if customer:
                    columns = ['C_ID', 'C_SSN', 'C_Name', 'Nationality', 'C_SocialStatus', 
                              'C_DateOfBirth', 'C_PassportNumber', 'C_Gender', 
                              'C_HealthStatus', 'C_Email', 'City', 'Country']
                    customer_dict = dict(zip(columns, customer))
                else:
                    customer_dict = {}
                
                cursor.close()
                conn.close()
                
                return render_template("update_customer.html",
                                     customer_data=customer_dict,
                                     message="SSN and Name are required!",
                                     message_type="error")
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Update the customer
            cursor.execute("""
                UPDATE Customers 
                SET C_Name = ?,
                    Nationality = ?,
                    C_SocialStatus = ?,
                    C_DateOfBirth = ?,
                    C_PassportNumber = ?,
                    C_Gender = ?,
                    C_HealthStatus = ?,
                    C_Email = ?,
                    City = ?,
                    Country = ?
                WHERE C_SSN = ?
            """, (
                c_name, nationality, c_socialstatus, c_dateofbirth,
                c_passportnumber, c_gender, c_healthstatus, c_email, 
                city, country, c_ssn
            ))
            
            rows_affected = cursor.rowcount
            conn.commit()
            
            # Get updated customer data
            cursor.execute("SELECT * FROM Customers WHERE C_SSN = ?", (c_ssn,))
            updated_customer = cursor.fetchone()
            
            if updated_customer:
                columns = ['C_ID', 'C_SSN', 'C_Name', 'Nationality', 'C_SocialStatus', 
                          'C_DateOfBirth', 'C_PassportNumber', 'C_Gender', 
                          'C_HealthStatus', 'C_Email', 'City', 'Country']
                customer_dict = dict(zip(columns, updated_customer))
            else:
                customer_dict = {}
            
            cursor.close()
            conn.close()
            
            if rows_affected > 0:
                return render_template("update_customer.html",
                                     customer_data=customer_dict,
                                     message="✅ Customer updated successfully!",
                                     message_type="success")
            else:
                return render_template("update_customer.html",
                                     customer_data=customer_dict,
                                     message="⚠️ No changes were made.",
                                     message_type="info")
            
        except Exception as e:
            # Try to re-fetch customer data for the form
            c_ssn = request.form.get("c_ssn")
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM Customers WHERE C_SSN = ?", (c_ssn,))
                customer = cursor.fetchone()
                
                if customer:
                    columns = ['C_ID', 'C_SSN', 'C_Name', 'Nationality', 'C_SocialStatus', 
                              'C_DateOfBirth', 'C_PassportNumber', 'C_Gender', 
                              'C_HealthStatus', 'C_Email', 'City', 'Country']
                    customer_dict = dict(zip(columns, customer))
                else:
                    customer_dict = {}
                
                cursor.close()
                conn.close()
                    
                return render_template("update_customer.html",
                                     customer_data=customer_dict,
                                     message=f"Error: {str(e)}",
                                     message_type="error")
            except:
                return redirect(url_for('view_customers',
                                      message=f"Error: {str(e)}",
                                      message_type="error"))


# =========================
# delete customer customers
# =========================

# DELETE CUSTOMER
@app.route("/delete_customer", methods=["GET"])
def delete_customer():
    ssn = request.args.get("ssn")
    
    if not ssn:
        return redirect(url_for('view_customers', 
                              message="No SSN provided for deletion",
                              message_type="error"))
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # First, get customer name for message
        cursor.execute("SELECT C_Name FROM Customers WHERE C_SSN = ?", (ssn,))
        customer = cursor.fetchone()
        
        if not customer:
            cursor.close()
            conn.close()
            return redirect(url_for('view_customers',
                                  message=f"No customer found with SSN: {ssn}",
                                  message_type="error"))
        
        customer_name = customer[0]
        
        # Delete the customer
        cursor.execute("DELETE FROM Customers WHERE C_SSN = ?", (ssn,))
        rows_deleted = cursor.rowcount
        
        conn.commit()
        cursor.close()
        conn.close()
        
        if rows_deleted > 0:
            return redirect(url_for('view_customers',
                                  message=f"✅ Customer '{customer_name}' (SSN: {ssn}) deleted successfully!",
                                  message_type="success"))
        else:
            return redirect(url_for('view_customers',
                                  message=f"⚠️ No customer was deleted.",
                                  message_type="error"))
    
    except Exception as e:
        return redirect(url_for('view_customers',
                              message=f"Error deleting customer: {str(e)}",
                              message_type="error"))




# =========================
# view all  staff 
# =========================

@app.route("/view_staff", methods=["GET"])
def view_staff():
    try:
        search_query = request.args.get("search", "").strip()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if search_query:
            # Search by name, SSN, or department
            cursor.execute("""
                SELECT * FROM Staff 
                WHERE St_Name LIKE ? OR St_SSN LIKE ? OR St_Department LIKE ?
                ORDER BY St_ID DESC
            """, (f'%{search_query}%', f'%{search_query}%', f'%{search_query}%'))
        else:
            # Get all staff
            cursor.execute("SELECT * FROM Staff ORDER BY St_ID DESC")
        
        staff_members = cursor.fetchall()
        
        # Convert rows to list of dictionaries for template
        staff_list = []
        if staff_members:
            # Define column names manually
            columns = ['St_ID', 'St_Name', 'St_JobTitle', 'St_MaritalStatus', 'St_Department', 
                      'St_Salary', 'St_Address', 'St_SSN', 'St_DateOfBirth', 'St_Gender']
            
            for row in staff_members:
                # Make sure row has enough elements
                if len(row) == len(columns):
                    staff_list.append(dict(zip(columns, row)))
                else:
                    # Pad with None if needed
                    padded_row = row + (None,) * (len(columns) - len(row))
                    staff_list.append(dict(zip(columns, padded_row)))
        
        cursor.close()
        conn.close()
        
        message = request.args.get("message", "")
        message_type = request.args.get("message_type", "")
        
        return render_template("view_staff.html", 
                             staff_members=staff_list,
                             search_query=search_query,
                             message=message,
                             message_type=message_type)
    
    except Exception as e:
        return render_template("view_staff.html",
                             staff_members=[],
                             message=f"Error loading staff: {str(e)}",
                             message_type="error")

# =========================
# add  staff 
# =========================
@app.route("/add_staff", methods=["GET", "POST"])
def add_staff():
    # GET → return HTML page
    if request.method == "GET":
        return render_template("add_staff.html", message=None)
    
    # POST → save data
    if request.method == "POST":
        # Get all the form data
        st_name = request.form.get("st_name")
        st_jobtitle = request.form.get("st_jobtitle")
        st_maritalstatus = request.form.get("st_maritalstatus")
        st_department = request.form.get("st_department")
        st_salary = request.form.get("st_salary")
        st_address = request.form.get("st_address")
        st_ssn = request.form.get("st_ssn")
        st_dateofbirth = request.form.get("st_dateofbirth")
        st_gender = request.form.get("st_gender")
        
        try:
            # Get database connection
            conn = get_db_connection()
            if conn is None:
                return render_template("add_staff.html", 
                                     message="Error: Could not connect to database",
                                     message_type="error",
                                     form_data=request.form)
            
            cursor = conn.cursor()
            
            # 1. Check if Staff SSN already exists
            cursor.execute("SELECT St_ID FROM Staff WHERE St_SSN = ?", (st_ssn,))
            existing_ssn = cursor.fetchone()
            
            if existing_ssn:
                cursor.close()
                conn.close()
                return render_template("add_staff.html", 
                                     message=f"Error: Staff with SSN '{st_ssn}' already exists!",
                                     message_type="error",
                                     form_data=request.form)
            
            # 2. Get the last St_ID from the Staff table
            cursor.execute("SELECT MAX(St_ID) FROM Staff")
            result = cursor.fetchone()
            
            # If there are no records yet, start with 1, otherwise add 1 to the max
            if result[0] is None:
                new_st_id = 1
            else:
                new_st_id = result[0] + 1
            
            # 3. Insert the new staff
            cursor.execute("""
                INSERT INTO Staff 
                (St_ID, St_Name, St_JobTitle, St_MaritalStatus, St_Department, 
                 St_Salary, St_Address, St_SSN, St_DateOfBirth, St_Gender) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                new_st_id, st_name, st_jobtitle, st_maritalstatus, st_department,
                float(st_salary) if st_salary else None, st_address, st_ssn, 
                st_dateofbirth, st_gender
            ))
            
            conn.commit()
            
            # Close connection
            cursor.close()
            conn.close()
            
            # Render the same page with success message
            success_message = f"✅ Staff '{st_name}' added successfully! Staff ID: {new_st_id}"
            return render_template("add_staff.html", 
                                 message=success_message, 
                                 message_type="success")
            
        except pyodbc.Error as e:
            # Handle specific database errors
            error_msg = str(e)
            
            if "PRIMARY KEY" in error_msg or "unique" in error_msg.lower():
                return render_template("add_staff.html", 
                                     message="Error: Duplicate data detected. SSN might already exist.",
                                     message_type="error",
                                     form_data=request.form)
            elif "cannot insert NULL" in error_msg or "NOT NULL" in error_msg:
                return render_template("add_staff.html", 
                                     message="Error: Required fields cannot be empty.",
                                     message_type="error",
                                     form_data=request.form)
            else:
                return render_template("add_staff.html", 
                                     message=f"Database Error: {error_msg}",
                                     message_type="error",
                                     form_data=request.form)
            
        except Exception as e:
            # Handle any other errors
            error_msg = str(e)
            if "duplicate" in error_msg.lower() or "already exists" in error_msg.lower():
                return render_template("add_staff.html", 
                                     message="Error: Staff with this information already exists.",
                                     message_type="error",
                                     form_data=request.form)
            else:
                return render_template("add_staff.html", 
                                     message=f"Error: {error_msg}",
                                     message_type="error",
                                     form_data=request.form)


# =========================
# update staff 
# =========================
@app.route("/update_staff", methods=["GET", "POST"])
def update_staff():
    # GET request - Show edit form with staff data
    if request.method == "GET":
        ssn = request.args.get("ssn")
        
        if not ssn:
            return redirect(url_for('view_staff', 
                                  message="No SSN provided",
                                  message_type="error"))
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Get staff data
            cursor.execute("SELECT * FROM Staff WHERE St_SSN = ?", (ssn,))
            staff = cursor.fetchone()
            
            if staff:
                # Define column names
                columns = ['St_ID', 'St_Name', 'St_JobTitle', 'St_MaritalStatus', 'St_Department', 
                          'St_Salary', 'St_Address', 'St_SSN', 'St_DateOfBirth', 'St_Gender']
                staff_dict = dict(zip(columns, staff))
            else:
                staff_dict = None
            
            cursor.close()
            conn.close()
            
            if staff_dict:
                return render_template("update_staff.html", 
                                     staff_data=staff_dict,
                                     message=None)
            else:
                return redirect(url_for('view_staff',
                                      message=f"No staff found with SSN: {ssn}",
                                      message_type="error"))
        
        except Exception as e:
            return redirect(url_for('view_staff',
                                  message=f"Error: {str(e)}",
                                  message_type="error"))
    
    # POST request - Process the update
    elif request.method == "POST":
        try:
            st_ssn = request.form.get("st_ssn")
            st_name = request.form.get("st_name")
            st_jobtitle = request.form.get("st_jobtitle")
            st_maritalstatus = request.form.get("st_maritalstatus")
            st_department = request.form.get("st_department")
            st_salary = request.form.get("st_salary")
            st_address = request.form.get("st_address")
            st_dateofbirth = request.form.get("st_dateofbirth")
            st_gender = request.form.get("st_gender")
            
            if not st_ssn or not st_name or not st_jobtitle or not st_department or not st_salary or not st_gender:
                # Re-fetch staff data to show in form again
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM Staff WHERE St_SSN = ?", (st_ssn,))
                staff = cursor.fetchone()
                
                if staff:
                    columns = ['St_ID', 'St_Name', 'St_JobTitle', 'St_MaritalStatus', 'St_Department', 
                              'St_Salary', 'St_Address', 'St_SSN', 'St_DateOfBirth', 'St_Gender']
                    staff_dict = dict(zip(columns, staff))
                else:
                    staff_dict = {}
                
                cursor.close()
                conn.close()
                
                return render_template("update_staff.html",
                                     staff_data=staff_dict,
                                     message="All required fields must be filled!",
                                     message_type="error")
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Update the staff
            cursor.execute("""
                UPDATE Staff 
                SET St_Name = ?,
                    St_JobTitle = ?,
                    St_MaritalStatus = ?,
                    St_Department = ?,
                    St_Salary = ?,
                    St_Address = ?,
                    St_DateOfBirth = ?,
                    St_Gender = ?
                WHERE St_SSN = ?
            """, (
                st_name, st_jobtitle, st_maritalstatus, st_department,
                float(st_salary) if st_salary else None, st_address, 
                st_dateofbirth, st_gender, st_ssn
            ))
            
            rows_affected = cursor.rowcount
            conn.commit()
            
            # Get updated staff data
            cursor.execute("SELECT * FROM Staff WHERE St_SSN = ?", (st_ssn,))
            updated_staff = cursor.fetchone()
            
            if updated_staff:
                columns = ['St_ID', 'St_Name', 'St_JobTitle', 'St_MaritalStatus', 'St_Department', 
                          'St_Salary', 'St_Address', 'St_SSN', 'St_DateOfBirth', 'St_Gender']
                staff_dict = dict(zip(columns, updated_staff))
            else:
                staff_dict = {}
            
            cursor.close()
            conn.close()
            
            if rows_affected > 0:
                return render_template("update_staff.html",
                                     staff_data=staff_dict,
                                     message="✅ Staff updated successfully!",
                                     message_type="success")
            else:
                return render_template("update_staff.html",
                                     staff_data=staff_dict,
                                     message="⚠️ No changes were made.",
                                     message_type="info")
            
        except Exception as e:
            # Try to re-fetch staff data for the form
            st_ssn = request.form.get("st_ssn")
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM Staff WHERE St_SSN = ?", (st_ssn,))
                staff = cursor.fetchone()
                
                if staff:
                    columns = ['St_ID', 'St_Name', 'St_JobTitle', 'St_MaritalStatus', 'St_Department', 
                              'St_Salary', 'St_Address', 'St_SSN', 'St_DateOfBirth', 'St_Gender']
                    staff_dict = dict(zip(columns, staff))
                else:
                    staff_dict = {}
                
                cursor.close()
                conn.close()
                    
                return render_template("update_staff.html",
                                     staff_data=staff_dict,
                                     message=f"Error: {str(e)}",
                                     message_type="error")
            except:
                return redirect(url_for('view_staff',
                                      message=f"Error: {str(e)}",
                                      message_type="error"))


# =========================
# update staff 
# =========================
@app.route("/delete_staff", methods=["GET"])
def delete_staff():
    ssn = request.args.get("ssn")
    
    if not ssn:
        return redirect(url_for('view_staff', 
                              message="No SSN provided for deletion",
                              message_type="error"))
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # First, get staff name for message
        cursor.execute("SELECT St_Name FROM Staff WHERE St_SSN = ?", (ssn,))
        staff = cursor.fetchone()
        
        if not staff:
            cursor.close()
            conn.close()
            return redirect(url_for('view_staff',
                                  message=f"No staff found with SSN: {ssn}",
                                  message_type="error"))
        
        staff_name = staff[0]
        
        # Delete the staff
        cursor.execute("DELETE FROM Staff WHERE St_SSN = ?", (ssn,))
        rows_deleted = cursor.rowcount
        
        conn.commit()
        cursor.close()
        conn.close()
        
        if rows_deleted > 0:
            return redirect(url_for('view_staff',
                                  message=f"✅ Staff '{staff_name}' (SSN: {ssn}) deleted successfully!",
                                  message_type="success"))
        else:
            return redirect(url_for('view_staff',
                                  message=f"⚠️ No staff was deleted.",
                                  message_type="error"))
    
    except pyodbc.Error as e:
        error_msg = str(e)
        if "foreign key constraint" in error_msg.lower():
            return redirect(url_for('view_staff',
                                  message=f"Error: Cannot delete staff '{staff_name}' because they have related records in other tables.",
                                  message_type="error"))
        else:
            return redirect(url_for('view_staff',
                                  message=f"Error deleting staff: {error_msg}",
                                  message_type="error"))
    
    except Exception as e:
        return redirect(url_for('view_staff',
                              message=f"Error deleting staff: {str(e)}",
                              message_type="error"))



# =========================
# VIEW ALL TOURIST DESTINATIONS
# =========================

@app.route("/view_destinations", methods=["GET"])
def view_destinations():
    try:
        search_query = request.args.get("search", "").strip()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if search_query:
            # Search by name, type, or purpose
            cursor.execute("""
                SELECT * FROM TouristDestination 
                WHERE TD_name LIKE ? OR TD_type LIKE ? OR TD_purpose LIKE ?
                ORDER BY TD_code DESC
            """, (f'%{search_query}%', f'%{search_query}%', f'%{search_query}%'))
        else:
            # Get all destinations
            cursor.execute("SELECT * FROM TouristDestination ORDER BY TD_code DESC")
        
        destinations = cursor.fetchall()
        
        # Convert rows to list of dictionaries for template
        destinations_list = []
        if destinations:
            # Define column names manually
            columns = ['TD_code', 'TD_type', 'TD_purpose', 'TD_name']
            
            for row in destinations:
                # Make sure row has enough elements
                if len(row) == len(columns):
                    destinations_list.append(dict(zip(columns, row)))
                else:
                    # Pad with None if needed
                    padded_row = row + (None,) * (len(columns) - len(row))
                    destinations_list.append(dict(zip(columns, padded_row)))
        
        cursor.close()
        conn.close()
        
        message = request.args.get("message", "")
        message_type = request.args.get("message_type", "")
        
        return render_template("view_destination.html", 
                             destinations=destinations_list,
                             search_query=search_query,
                             message=message,
                             message_type=message_type)
    
    except Exception as e:
        return render_template("view_destination.html",
                             destinations=[],
                             message=f"Error loading destinations: {str(e)}",
                             message_type="error")


# =========================
# CREATE NEW DESTINATION
# =========================

@app.route("/create_destination", methods=["GET", "POST"])
def create_destination():
    # GET → return HTML page
    if request.method == "GET":
        return render_template("add_destination.html", message=None)
    
    # POST → save data
    if request.method == "POST":
        # Get all the form data
        td_type = request.form.get("td_type")
        td_purpose = request.form.get("td_purpose")
        td_name = request.form.get("td_name")
        
        try:
            # Get database connection
            conn = get_db_connection()
            if conn is None:
                return render_template("add_destination.html", 
                                     message="Error: Could not connect to database",
                                     message_type="error",
                                     form_data=request.form)
            
            cursor = conn.cursor()
            
            # 1. Check if Destination name already exists (optional - depends on your business rules)
            # If you want to prevent duplicate destination names, uncomment this:
            # cursor.execute("SELECT TD_code FROM TouristDestination WHERE TD_name = ?", (td_name,))
            # existing_name = cursor.fetchone()
            
            # if existing_name:
            #     cursor.close()
            #     conn.close()
            #     return render_template("add_destination.html", 
            #                          message=f"Error: Destination with name '{td_name}' already exists!",
            #                          message_type="error",
            #                          form_data=request.form)
            
            # 2. Get the last TD_code from the TouristDestination table
            cursor.execute("SELECT MAX(TD_code) FROM TouristDestination")
            result = cursor.fetchone()
            
            # If there are no records yet, start with 1, otherwise add 1 to the max
            if result[0] is None:
                new_td_code = 1
            else:
                new_td_code = result[0] + 1
            
            # 3. Insert the new destination
            cursor.execute("""
                INSERT INTO TouristDestination 
                (TD_code, TD_type, TD_purpose, TD_name) 
                VALUES (?, ?, ?, ?)
            """, (
                new_td_code, 
                td_type if td_type else None, 
                td_purpose if td_purpose else None, 
                td_name
            ))
            
            conn.commit()
            
            # Close connection
            cursor.close()
            conn.close()
            
            # Render the same page with success message
            success_message = f"✅ Destination '{td_name}' added successfully! Destination ID: {new_td_code}"
            return render_template("add_destination.html", 
                                 message=success_message, 
                                 message_type="success")
            
        except pyodbc.Error as e:
            # Handle specific database errors
            error_msg = str(e)
            
            if "PRIMARY KEY" in error_msg or "unique" in error_msg.lower():
                return render_template("add_destination.html", 
                                     message="Error: Duplicate ID detected. Please try again.",
                                     message_type="error",
                                     form_data=request.form)
            elif "cannot insert NULL" in error_msg or "NOT NULL" in error_msg:
                return render_template("add_destination.html", 
                                     message="Error: Destination name is required and cannot be empty.",
                                     message_type="error",
                                     form_data=request.form)
            else:
                return render_template("add_destination.html", 
                                     message=f"Database Error: {error_msg}",
                                     message_type="error",
                                     form_data=request.form)
            
        except Exception as e:
            # Handle any other errors
            error_msg = str(e)
            if "duplicate" in error_msg.lower() or "already exists" in error_msg.lower():
                return render_template("add_destination.html", 
                                     message="Error: Destination with this information already exists.",
                                     message_type="error",
                                     form_data=request.form)
            else:
                return render_template("add_destination.html", 
                                     message=f"Error: {error_msg}",
                                     message_type="error",
                                     form_data=request.form)



# =========================
# update DESTINATION
# =========================
@app.route("/update_destination", methods=["GET", "POST"])
def update_destination():
    # GET request - Show edit form with destination data
    if request.method == "GET":
        td_code = request.args.get("td_code")
        
        if not td_code:
            return redirect(url_for('view_destinations', 
                                  message="No Destination ID provided",
                                  message_type="error"))
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Get destination data
            cursor.execute("SELECT * FROM TouristDestination WHERE TD_code = ?", (td_code,))
            destination = cursor.fetchone()
            
            if destination:
                # Define column names
                columns = ['TD_code', 'TD_type', 'TD_purpose', 'TD_name']
                destination_dict = dict(zip(columns, destination))
            else:
                destination_dict = None
            
            cursor.close()
            conn.close()
            
            if destination_dict:
                return render_template("update_destination.html", 
                                     destination_data=destination_dict,
                                     message=None)
            else:
                return redirect(url_for('view_destinations',
                                      message=f"No destination found with ID: {td_code}",
                                      message_type="error"))
        
        except Exception as e:
            return redirect(url_for('view_destinations',
                                  message=f"Error: {str(e)}",
                                  message_type="error"))
    
    # POST request - Process the update
    elif request.method == "POST":
        try:
            td_code = request.form.get("td_code")
            td_type = request.form.get("td_type")
            td_purpose = request.form.get("td_purpose")
            td_name = request.form.get("td_name")
            
            if not td_code or not td_name:
                # Re-fetch destination data to show in form again
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM TouristDestination WHERE TD_code = ?", (td_code,))
                destination = cursor.fetchone()
                
                if destination:
                    columns = ['TD_code', 'TD_type', 'TD_purpose', 'TD_name']
                    destination_dict = dict(zip(columns, destination))
                else:
                    destination_dict = {}
                
                cursor.close()
                conn.close()
                
                return render_template("update_destination.html",
                                     destination_data=destination_dict,
                                     message="Destination name is required!",
                                     message_type="error")
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Update the destination
            cursor.execute("""
                UPDATE TouristDestination 
                SET TD_type = ?,
                    TD_purpose = ?,
                    TD_name = ?
                WHERE TD_code = ?
            """, (
                td_type if td_type else None, 
                td_purpose if td_purpose else None, 
                td_name, 
                td_code
            ))
            
            rows_affected = cursor.rowcount
            conn.commit()
            
            # Get updated destination data
            cursor.execute("SELECT * FROM TouristDestination WHERE TD_code = ?", (td_code,))
            updated_destination = cursor.fetchone()
            
            if updated_destination:
                columns = ['TD_code', 'TD_type', 'TD_purpose', 'TD_name']
                destination_dict = dict(zip(columns, updated_destination))
            else:
                destination_dict = {}
            
            cursor.close()
            conn.close()
            
            if rows_affected > 0:
                return render_template("update_destination.html",
                                     destination_data=destination_dict,
                                     message="✅ Destination updated successfully!",
                                     message_type="success")
            else:
                return render_template("update_destination.html",
                                     destination_data=destination_dict,
                                     message="⚠️ No changes were made.",
                                     message_type="info")
            
        except Exception as e:
            # Try to re-fetch destination data for the form
            td_code = request.form.get("td_code")
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM TouristDestination WHERE TD_code = ?", (td_code,))
                destination = cursor.fetchone()
                
                if destination:
                    columns = ['TD_code', 'TD_type', 'TD_purpose', 'TD_name']
                    destination_dict = dict(zip(columns, destination))
                else:
                    destination_dict = {}
                
                cursor.close()
                conn.close()
                    
                return render_template("update_destination.html",
                                     destination_data=destination_dict,
                                     message=f"Error: {str(e)}",
                                     message_type="error")
            except:
                return redirect(url_for('view_destinations',
                                      message=f"Error: {str(e)}",
                                      message_type="error"))
# =========================
# DELETE DESTINATION
# =========================

@app.route("/delete_destination", methods=["GET"])
def delete_destination():
    td_code = request.args.get("td_code")
    
    if not td_code:
        return redirect(url_for('view_destinations', 
                              message="No Destination ID provided for deletion",
                              message_type="error"))
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # First, get destination name for message
        cursor.execute("SELECT TD_name FROM TouristDestination WHERE TD_code = ?", (td_code,))
        destination = cursor.fetchone()
        
        if not destination:
            cursor.close()
            conn.close()
            return redirect(url_for('view_destinations',
                                  message=f"No destination found with ID: {td_code}",
                                  message_type="error"))
        
        destination_name = destination[0]
        
        # Delete the destination
        cursor.execute("DELETE FROM TouristDestination WHERE TD_code = ?", (td_code,))
        rows_deleted = cursor.rowcount
        
        conn.commit()
        cursor.close()
        conn.close()
        
        if rows_deleted > 0:
            return redirect(url_for('view_destinations',
                                  message=f"✅ Destination '{destination_name}' (ID: {td_code}) deleted successfully!",
                                  message_type="success"))
        else:
            return redirect(url_for('view_destinations',
                                  message=f"⚠️ No destination was deleted.",
                                  message_type="error"))
    
    except pyodbc.Error as e:
        error_msg = str(e)
        if "foreign key constraint" in error_msg.lower():
            return redirect(url_for('view_destinations',
                                  message=f"Error: Cannot delete destination '{destination_name}' because it has related records in other tables.",
                                  message_type="error"))
        else:
            return redirect(url_for('view_destinations',
                                  message=f"Error deleting destination: {error_msg}",
                                  message_type="error"))
    
    except Exception as e:
        return redirect(url_for('view_destinations',
                              message=f"Error deleting destination: {str(e)}",
                              message_type="error"))
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if request.method == "GET":
            # Get destination details for confirmation
            cursor.execute("""
                SELECT * FROM TouristDestination WHERE TD_code = ?
            """, (td_code,))
            
            destination = cursor.fetchone()
            
            if not destination:
                flash("Destination not found!", "error")
                return redirect(url_for('view_destinations'))
            
            destination_dict = {
                'TD_code': destination.TD_code,
                'TD_type': destination.TD_type,
                'TD_purpose': destination.TD_purpose,
                'TD_name': destination.TD_name
            }
            
            cursor.close()
            conn.close()
            
            return render_template("delete_destination.html", 
                                 destination=destination_dict)
        
        elif request.method == "POST":
            # Confirm deletion
            if request.form.get("confirm") == "yes":
                # First get destination name for message
                cursor.execute("""
                    SELECT TD_name FROM TouristDestination WHERE TD_code = ?
                """, (td_code,))
                
                destination_name = cursor.fetchone().TD_name
                
                # Delete the destination
                cursor.execute("""
                    DELETE FROM TouristDestination WHERE TD_code = ?
                """, (td_code,))
                
                conn.commit()
                
                cursor.close()
                conn.close()
                
                flash(f"Destination '{destination_name}' deleted successfully!", "success")
            else:
                flash("Deletion cancelled.", "info")
            
            return redirect(url_for('view_destinations'))
    
    except pyodbc.Error as e:
        flash(f"Database error: {str(e)}", "error")
        return redirect(url_for('view_destinations'))
    except Exception as e:
        flash(f"Error deleting destination: {str(e)}", "error")
        return redirect(url_for('view_destinations'))


                                      

@app.route("/add_student")
def add_student():
    conn, error = get_db_connection()
    if error:
        return {"error": error}, 500

    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO Activities (A_ID, A_Name , A_Type , A_Price , A_Description) VALUES (?, ?,?,?,?)",
        (1,"Kiro","any", 22,"any")
    )

    conn.commit()
    conn.close()

    return {"message": "activity added successfully"}

if __name__ == "__main__":
    app.run(debug=True)
