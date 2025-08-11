from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import re


app=Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return jsonify({"message": "Welcome to flask API"}), 200

def get_db_connection():
    conn=mysql.connector.connect(
        host='localhost',
        user='root',
        password='',  # Replace this with your MySQL root password
        database='new_databases_clients'
    )
    conn.autocommit = True  # Auto commit transactions (optional)
    return conn

def create_client_tables(client_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Switch to the newly created database
        cursor.execute(f"USE {client_name}")
       # cursor.execute("CREATE TABLE client (id INT AUTO_INCREMENT PRIMARY KEY, client_name VARCHAR(225) " \
       # "NOT NULL UNIQUE, email VARCHAR(225) NOT NULL UNIQUE)")
        cursor.execute("CREATE TABLE company (id INT AUTO_INCREMENT PRIMARY KEY, company_name VARCHAR(255) " \
        "NOT NULL UNIQUE, address VARCHAR(255) NOT NULL, state VARCHAR(255) NOT NULL, contact_person VARCHAR(255) NOT NULL, " \
        "email_id VARCHAR(255) NOT NULL UNIQUE, mobile VARCHAR(255) NOT NULL UNIQUE)")
        cursor.execute("CREATE TABLE user_group (id INT AUTO_INCREMENT PRIMARY KEY NOT NULL,user_group_name VARCHAR(255) NOT NULL, " \
        "company_id INT NOT NULL,FOREIGN KEY (company_id) REFERENCES company(id) ON DELETE CASCADE ON UPDATE CASCADE)")
        cursor.execute("CREATE TABLE user (id INT AUTO_INCREMENT PRIMARY KEY NOT NULL, user_name VARCHAR(255) NOT NULL, email_id VARCHAR(255) NOT NULL UNIQUE" \
        ", mobile VARCHAR(255) NOT NULL UNIQUE, company_id INT NOT NULL, user_group_id INT NOT NULL,  FOREIGN KEY (company_id) REFERENCES " \
        "company(id) ON DELETE CASCADE ON UPDATE CASCADE, FOREIGN KEY (user_group_id) REFERENCES user_group(id) ON DELETE CASCADE ON UPDATE CASCADE)")
        cursor.execute("CREATE TABLE create_user (id INT AUTO_INCREMENT PRIMARY KEY NOT NULL, user_name INT NOT NULL, company_name INT NOT NULL, " \
        "user_group INT NOT NULL, FOREIGN KEY (user_name) REFERENCES user(id) ON DELETE CASCADE ON UPDATE CASCADE, FOREIGN KEY (company_name) REFERENCES " \
        "company(id) ON DELETE CASCADE ON UPDATE CASCADE, FOREIGN KEY (user_group) REFERENCES user_group(id) ON DELETE CASCADE ON UPDATE CASCADE)")
        cursor.execute("CREATE TABLE nature (id INT AUTO_INCREMENT PRIMARY KEY NOT NULL, nature_name VARCHAR(45) NOT NULL UNIQUE)")
        cursor.execute("INSERT INTO nature (nature_name) VALUES('Task'),('Bug'),('Discussion'),('Issue'),('Meeting'),('Todo')")
        cursor.execute("CREATE TABLE priority (id INT AUTO_INCREMENT PRIMARY KEY NOT NULL, priority_name VARCHAR(255) NOT NULL UNIQUE)")
        cursor.execute("INSERT INTO priority (priority_name) VALUES ('High'),('Normal'),('Low')")
        cursor.execute("CREATE TABLE status (id INT AUTO_INCREMENT PRIMARY KEY NOT NULL, status_name VARCHAR(255) NOT NULL UNIQUE)")
        cursor.execute("INSERT INTO status(status_name) VALUES ('Draft'),('Active'),('Suspended'),('Completed')")
        cursor.execute("CREATE TABLE project_type (id INT AUTO_INCREMENT PRIMARY KEY NOT NULL, name VARCHAR(255) NOT NULL UNIQUE, project_code VARCHAR(255) NOT NULL UNIQUE)")
        cursor.execute("INSERT INTO project_type (name, project_code) VALUES ('Tally','TLY'),('Development','DEV'),('Analysis','AA'),('Web','W')")
        cursor.execute("CREATE TABLE projects (id INT AUTO_INCREMENT PRIMARY KEY, project_type INT NOT NULL, " \
        "project_code VARCHAR(255) NOT NULL UNIQUE, proj_name VARCHAR(255) NOT NULL, start_date DATETIME NOT NULL, end_date DATETIME NOT NULL, " \
        "proj_company INT NOT NULL, proj_manager INT NOT NULL, status INT NOT NULL, priority INT NOT NULL, FOREIGN KEY (project_type) REFERENCES " \
        "project_type(id) ON DELETE CASCADE ON UPDATE CASCADE, FOREIGN KEY (proj_company) REFERENCES company(id) ON DELETE CASCADE ON UPDATE CASCADE, " \
        "FOREIGN KEY (proj_manager) REFERENCES user(id) ON DELETE CASCADE ON UPDATE CASCADE, FOREIGN KEY (status) REFERENCES status(id) ON DELETE " \
        "CASCADE ON UPDATE CASCADE, FOREIGN KEY (priority) REFERENCES priority(id) ON DELETE CASCADE ON UPDATE CASCADE)")
        cursor.execute("CREATE TABLE project_task (id INT AUTO_INCREMENT PRIMARY KEY, project_id INT NOT NULL, task_name VARCHAR(255) " \
        "NOT NULL, nature INT NOT NULL, descriiption VARCHAR(255), user INT, user_group INT, start_date DATETIME NOT NULL, " \
        #"end_date DATETIME NOT NULL, " \
        "number INT NOT NULL, duration VARCHAR(45) NOT NULL, status INT NOT NULL, priority INT NOT NULL, sub_task INT, level INT NOT NULL, FOREIGN KEY (project_id) " \
        "REFERENCES projects(id) ON DELETE CASCADE ON UPDATE CASCADE, FOREIGN KEY (nature) REFERENCES nature(id) ON DELETE CASCADE ON UPDATE CASCADE, " \
        "FOREIGN KEY (user) REFERENCES user(id) ON DELETE CASCADE ON UPDATE CASCADE, FOREIGN KEY (user_group) REFERENCES user_group(id) " \
        "ON DELETE CASCADE ON UPDATE CASCADE, FOREIGN KEY (status) REFERENCES status(id) ON DELETE CASCADE ON UPDATE CASCADE, FOREIGN KEY (priority) REFERENCES " \
        "priority(id) ON DELETE CASCADE ON UPDATE CASCADE, FOREIGN KEY (sub_task) REFERENCES project_task(id) ON DELETE CASCADE ON UPDATE CASCADE)")
        cursor.execute("CREATE TABLE dependencies (task_id INT NOT NULL, depends_on_task_id INT NOT NULL, FOREIGN KEY (task_id) REFERENCES project_task(id) " \
        "ON DELETE CASCADE ON UPDATE CASCADE, FOREIGN KEY (depends_on_task_id) REFERENCES project_task(id) ON DELETE CASCADE ON UPDATE CASCADE)")


        return True
    
    except mysql.connector.Error as err:
        return False, str(err)
    
    finally:
        cursor.close()
        conn.close()

@app.route('/create_database', methods=['POST'])
def create_database():

    data=request.get_json()
    client=data.get("client_name")
    mobile_number=data.get("mobile")
    email_id=data.get("email")

    if not client:
        return jsonify({"error": "This field is required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)



    cursor.execute("SELECT * from clients_check where client_name = %s and mobile = %s and email_id = %s",(client,mobile_number,email_id,))
    data1=cursor.fetchone()

    if data1:
        return jsonify({"message": "Client already present"}), 200

    cursor.execute("INSERT INTO clients_check (client_name, mobile, email_id)values(%s,%s,%s) ",(client,mobile_number,email_id))

    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {client}")

    table_creation = create_client_tables(client)

    if table_creation:
        return jsonify({"message": "Client created successfully"}), 200

    cursor.close()
    conn.close()

@app.route('/fetch_clients', methods=['GET'])
def fetch_clients():

    try:

        conn=get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT client_name from clients_check")

        data=cursor.fetchall()

        client_names=[]
        for client in data:
            client_names.append(client['client_name'])

        return jsonify({"clients": client_names}), 200

    except mysql.connector.Error as err:
        return jsonify({"error": str(err)}), 500

    finally:
        # Make sure to close cursor and connection
        cursor.close()
        conn.close()


@app.route('/add_company', methods=['POST'])
def add_company():
    data = request.get_json()
    client_name = data.get("client_name")
    company_name = data.get("company_name")
    address = data.get("address")
    state = data.get("state")
    contact_person = data.get("contact_person")
    email_id = data.get("email_id")
    mobile = data.get("mobile")
    client='new_databases_clients'

    conn = get_db_connection()  # Ensure you're using the correct database
    cursor = conn.cursor(dictionary=True)

    print(f"Inserting into database: {client_name}")  # Debugging

    if not company_name or not address or not state or not contact_person or not email_id or not mobile:
        return jsonify({"error": "All fields are required!"}), 400

    try:

        cursor.execute(f" USE {client}")

        cursor.execute("SELECT id FROM clients_check WHERE client_name=%s",(client_name,))
        dataa=cursor.fetchone()
        print(dataa['id'])

        if not dataa:
            print("Client not found in DB")
            return ({"error" : "No such client present"}), 400
        
        print("VALUES:", contact_person, email_id, company_name, dataa['id'])

        cursor.execute("INSERT INTO user_company (user_name,email,company_name,client) VALUES (%s,%s,%s,%s)",
                       (contact_person,email_id,company_name,dataa['id'],))
        
        print("Ye data added ")
        cursor.execute(f" USE {client_name}")
        query = """
        INSERT INTO company (company_name, address, state, contact_person, email_id, mobile) 
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        values = (company_name, address, state, contact_person, email_id, mobile)
        
        cursor.execute(query, values)

        conn.commit()  # Ensure data is committed to the database
        
        print(f"Inserted company: {company_name}")  # Debugging

        return jsonify({"message": "Company created successfully"}), 200

    except Exception as e:
        conn.rollback()  # Rollback if there's an error
        return jsonify({"error": str(e)}), 500

    finally:
        cursor.close()
        conn.close()


@app.route('/fetch_companies', methods=["GET"])
def fetch_companies():

    client=request.args.get("client_name")

    if not client:
        return jsonify({"error": "Client must be selected first"}), 400


    try:

        conn=get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(f"USE {client}")
        cursor.execute("Select company_name from company")

        data1=cursor.fetchall()

        company_names=[]
        for comp in data1:
            company_names.append(comp['company_name'])

        return jsonify({"companies": company_names}), 200

    except mysql.connector.Error as err:
        return jsonify({"error": str(err)}), 500

    finally:
        # Make sure to close cursor and connection
        cursor.close()
        conn.close()



@app.route('/user_group_create', methods=['POST'])
def user_group_create():
    data = request.get_json()
    client_name = data.get("client_name")
    company_name = data.get("company_name")
    user_group_name = data.get("user_group_name")

    print(f"Received Data: Client - {client_name}, Company - {company_name}, User Group - {user_group_name}")

    if not client_name or not company_name or not user_group_name:
        print("Missing required fields!")
        return jsonify({"error": "All fields are required!"}), 400

    try:
        conn = get_db_connection()  # Ensure correct DB selection
        cursor = conn.cursor(dictionary=True)

        cursor.execute("USE {}".format(client_name))  # Ensure correct database

        # Fetch company ID
        cursor.execute("SELECT id FROM company WHERE company_name=%s", (company_name,))
        company = cursor.fetchone()

        if not company:
            print("Company not found!")  # Debugging
            return jsonify({"error": "Company not found"}), 400

        company_id = company["id"]
        print(f"Company ID: {company_id}")  # Debugging

        # Check if the user group already exists
        cursor.execute("SELECT * FROM user_group WHERE user_group_name=%s AND company_id=%s", (user_group_name, company_id))
        existing_group = cursor.fetchone()

        if existing_group:
            print("User group already exists!")  # Debugging
            return jsonify({"error": "User Group already exists"}), 400

        # Insert user group
        query = "INSERT INTO user_group (user_group_name, company_id) VALUES (%s, %s)"
        cursor.execute(query, (user_group_name, company_id))
        conn.commit()
        print(f"Inserted User Group: {user_group_name}")  # Debugging

        return jsonify({"message": "User Group Created Successfully"}), 200

    except Exception as e:
        conn.rollback()  # Rollback if an error occurs
        print(f"Error: {e}")  # Debugging
        return jsonify({"error": str(e)}), 500

    finally:
        cursor.close()
        conn.close()


@app.route('/fetch_user_group',methods=['GET'])
def fetch_user_group():

    client=request.args.get("client_name")
    company=request.args.get("company_name")

    if not client:
        return jsonify({"error": "Client must be selected first"}), 400

    if not company:
        return jsonify({"error": "Company must be selected first"}), 400

    try:

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(f"USE {client}")
        cursor.execute("Select user_group_name from user_group where company_id = (SELECT id from company WHERE company_name = %s)",(company,))

        data=cursor.fetchall()

        user_groups=[]
        for group in data:
            user_groups.append(group['user_group_name'])

        return jsonify({"user_groups": user_groups}), 200

    except mysql.connector.Error as err:
        return jsonify({"error": str(err)}), 500

    finally:
        # Make sure to close cursor and connection
        cursor.close()
        conn.close()



@app.route('/insert_user', methods=['POST'])
def insert_user():
    data = request.get_json()
    client = data.get("client_name")
    company = data.get("company_name")
    user_group = data.get("user_group_name")
    user = data.get("user_name")
    emailid = data.get("email_id")
    mobile = data.get("mobile_number")

    print(f"Received Data: Client - {client}, Company - {company}, User Group - {user_group}, User - {user}, Email - {emailid}, Mobile - {mobile}")

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Ensure the correct database is used
        cursor.execute(f"USE {client}")
        print(f"Using database: {client}")

        # Fetch company ID
        cursor.execute("SELECT id FROM company WHERE company_name=%s", (company,))
        data1 = cursor.fetchone()

        if not data1:
            print("Company not found!")  # Debugging
            return jsonify({"error": "Company not found"}), 400

        d1 = data1['id']
        print(f"Company ID: {d1}")

        # Fetch user group ID
        cursor.execute("SELECT id FROM user_group WHERE user_group_name=%s AND company_id=%s", (user_group, d1))
        data2 = cursor.fetchone()

        if not data2:
            print("User Group not found!")  # Debugging
            cursor.execute("SELECT id FROM user_group WHERE user_group_name=%s", (user_group,))
            data2=cursor.fetchone()
            if not data2:
                return jsonify({"error": "User Group not found"}), 400



        d2 = data2['id']
        print(f"User Group ID: {d2}")

        # Check if the user already exists
        cursor.execute("SELECT * FROM user WHERE user_name=%s AND email_id=%s AND mobile=%s AND company_id=%s AND user_group_id=%s",
                       (user, emailid, mobile, d1, d2))
        data3 = cursor.fetchone()

        if data3:
            print("User already exists!")  # Debugging
            return jsonify({"error": "User already exists"}), 400

        # Insert the new user
        query = "INSERT INTO user (user_name, email_id, mobile, company_id, user_group_id) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (user, emailid, mobile, d1, d2))
        cursor.execute("SELECT id FROM user WHERE user_name=%s AND company_id=%s AND user_group_id=%s",(user,d1,d2,))
        dataa=cursor.fetchone()
        cursor.execute("INSERT INTO create_user (user_name,company_name,user_group) VALUES (%s,%s,%s)",(dataa['id'],d1,d2,))
        cursor.execute(f"USE {'new_databases_clients'}")
        cursor.execute("SELECT id FROM clients_check WHERE client_name=%s",(client,))
        dataa1=cursor.fetchone()
        cursor.execute("INSERT INTO user_create (user,emailid,client) VALUES (%s,%s,%s)",(user,emailid,dataa1['id'],))
        conn.commit()  # Ensure data is saved
        print(f"Inserted User: {user}")

        return jsonify({"message": "User Created Successfully"}), 200

    except Exception as e:
        conn.rollback()  # Rollback if there's an error
        print(f"Error: {e}")  # Debugging
        return jsonify({"error": str(e)}), 500

    finally:
        cursor.close()
        conn.close()

    
@app.route("/get_clients", methods=["GET"])  
def get_clients():
    conn = get_db_connection()  # Connect to default 'cctv' database
    cursor = conn.cursor(dictionary=True)


    try:
        cursor.execute("SELECT client_name FROM clients_check")
        clients = cursor.fetchall()  
        return jsonify({"clients": clients})
    except Exception as e:
        return jsonify({"error": str(e)})
    finally:
        cursor.close()
        conn.close()




@app.route("/get_companies/<client_name>", methods=["GET"])
def get_companies(client_name):
    client_db = client_name.lower().replace(" ", "_")  # Convert client name to database format
    
    try:
        conn = get_db_connection()  # Connect to client-specific database
        cursor = conn.cursor(dictionary=True)

        cursor.execute(f" USE {client_name}")
        cursor.execute("SELECT * FROM company")  # Fetch all company details
        companies = cursor.fetchall()
        return jsonify({"companies": companies})
    
    except Exception as e:
        return jsonify({"error": str(e)})
    
    finally:
        cursor.close()
        conn.close()


@app.route("/get_user_groups/<client_name>/<company_id>", methods=["GET"])
def get_user_groups(client_name, company_id):
    client_db = client_name.lower().replace(" ", "_")  # Convert client name to DB format

    try:
        conn = get_db_connection()  # Connect to client-specific database
        cursor = conn.cursor(dictionary=True)

        cursor.execute(f" USE {client_name}")

        # Fetch user groups where company_id matches
        query = """
            SELECT user_group_name FROM user_group
            WHERE company_id = %s
            ORDER BY user_group_name
        """
        cursor.execute(query, (company_id,))
        results = cursor.fetchall()

        # Convert results to list of user group names
        user_groups = [row["user_group_name"] for row in results]

        return jsonify({"user_groups": user_groups})

    except Exception as e:
        return jsonify({"error": str(e)})

    finally:
        cursor.close()
        conn.close()


@app.route("/get_users/<client_name>/<company_id>", methods=["GET"])
def get_users(client_name, company_id):
    client_db = client_name.lower().replace(" ", "_")  # Convert client name to DB format
    
    try:
        conn = get_db_connection()  # Connect to client-specific database
        cursor = conn.cursor(dictionary=True)

        cursor.execute(f"USE {client_name}")

        # Corrected query: Ensures all users are fetched, even if they don't have a matching user_group
        query = """
            SELECT u.id, u.user_name, u.email_id, u.mobile, u.company_id, 
                   COALESCE(ug.user_group_name, 'N/A') AS user_group_name
            FROM user u
            LEFT JOIN user_group ug 
            ON u.user_group_id = ug.id
            WHERE u.company_id = %s
        """
        cursor.execute(query, (company_id,))
        users = cursor.fetchall()

        return jsonify({"users": users})
    
    except Exception as e:
        return jsonify({"error": str(e)})
    
    finally:
        cursor.close()
        conn.close()


@app.route("/get_users_by_group/<client_name>/<company_id>/<user_group_name>", methods=["GET"])
def get_users_by_group(client_name, company_id, user_group_name):
    client_db = client_name.lower().replace(" ", "_")  # Convert client name to DB format

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)


        cursor.execute(f" USE {client_name}")


        # Get user_group_id from user_group_name
        cursor.execute("SELECT id FROM user_group WHERE user_group_name = %s AND company_id = %s", 
                       (user_group_name, company_id))
        user_group = cursor.fetchone()

        if not user_group:
            return jsonify({"users": []})  # If no such user group exists, return empty list

        user_group_id = user_group["id"]

        # Fetch users under this user group and company
        query = """
            SELECT user_name, email_id, mobile FROM user
            WHERE user_group_id = %s AND company_id = %s
        """
        cursor.execute(query, (user_group_id, company_id))
        users = cursor.fetchall()

        return jsonify({"users": users})

    except Exception as e:
        return jsonify({"error": str(e)})

    finally:
        cursor.close()
        conn.close()




'''
@app.route('/create_database', methods=['POST'])
def create_database():

    data = request.get_json()  # Use get_json() to parse the incoming JSON data
    client = data.get("client_name")

    if not client:
        return jsonify({"error": "required field"}), 400
    
    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM clients_check where client_name = %s", (client,))
    data=cursor.fetchone()

    if data:
        return jsonify({"message": "database already exists"}), 200
    
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {client}")

    cursor.execute("INSERT INTO clients_check (client_name) VALUES (%s)", (client,))

    table_creation=create_client_tables(client)

    if table_creation:
        return jsonify({"message": "Client created successfully"}), 200

    cursor.close()
    conn.close()
    
    return jsonify({"error": "error creating database"}), 500
    
'''

@app.route('/get_priviliges', methods=['GET'])
def get_priviliges():

    data=request.args.get()
    admin_name=data.get("admin_name")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute("Select id FROM admin where name=%s",(admin_name,))
    data1=cursor.fetchone()

    if not data1:
        return jsonify({"error" : "no admin present"}), 400

    cursor.execute("SELECT privilige_id FROM give_priviliges WHERE admin_id=%s",(data1['id'],))

    data2=cursor.fetchall()

    if not data2:
        return jsonify({"message" : "no priviliges assigned yet"}), 200

    p=[]
    for d in data2:
        cursor.execute("SELECT privilige FROM priviliges where id=%s",(d['privilige_id']))
        data3=cursor.fetchone()
        p.append(data3['privilige'])

    cursor.close()
    conn.close()
    
    return jsonify({"priviliges": p}), 200
    
@app.route("/get_company", methods=['GET'])
def get_company():
    useremail = request.args.get("user")
    client = request.args.get("client")

    if not useremail:
        return {"error": "User not provided"}, 400
    
    print("Using client schema:", client)  # For debugging

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    '''cursor.execute("SELECT company_name FROM user_company WHERE email=%s",(useremail,))
    dd=cursor.fetchone()

    if dd:
        return ({"message" : dd}), 200
    '''
    
    cursor.execute("SELECT user FROM user_create WHERE emailid=%s",(useremail,))
    user=cursor.fetchone()

    if not user:
        return {"error": "User not found in user_create"}, 400

    try:
        cursor.execute(f"USE `{client}`")  # Using backticks for schema safety
    except Exception as e:
        print("USE failed:", e)
        return {"error": f"Invalid client or access denied: {e}"}, 500
    
    cursor.execute("SELECT id FROM user WHERE user_name=%s",(user['user'],))
    data1 = cursor.fetchone()
    #print(data1['id'])

    if not data1:
        return ({"error" : "No such user present"}), 400

    cursor.execute("SELECT DISTINCT company_name FROM create_user WHERE user_name=%s",(data1['id'],))
    data2 = cursor.fetchall()
    data=[]
    for i in data2:
        cursor.execute("SELECT company_name FROM company WHERE id=%s",(i['company_name'],))
        data3 = cursor.fetchone()

        if data3:
            print(data3['company_name'])
            data.append(data3)

    cursor.close()
    conn.close()
    print("GOT company")
    return {"message": data}, 200




#@app.route("/get_company", methods=['GET'])
#def get_company():
 #   client = request.args.get("client")
  # conn=get_db_connection()
# cursor=conn.cursor(dictionary=True)
#
 #   cursor.execute(f"USE {client}")
#
 #   cursor.execute("SELECT company_name FROM company")
#
 #   data=cursor.fetchall()
  #  cursor.close()
   # conn.close()
    #return({"message":data}), 200
# @app.route("/select_user", methods=['GET'])
#def select_user():
    
 #   company = request.args.get('company')
  #  conn = get_db_connection()
    #cursor = conn.cursor(dictionary=True)
   # cursor.execute(f"USE {'c1'}")

    # 1. Get the company ID
    #cursor.execute("SELECT id FROM company WHERE company_name = %s", (company,))
    #company_data = cursor.fetchone()
    #if not company_data:
    #    return {"error": "Company not found"}, 404

    #company_id = company_data['id']

    # 2. Get all users for the company
    #cursor.execute("SELECT id, user_name, user_group FROM user WHERE company_id = %s", (company_id,))
    #users = cursor.fetchall()

    #user_data = []

    # 3. For each user, get the group name
    #for user in users:
     #   user_name = user['user_name']
      #  group_id = user['user_group']

       # cursor.execute("SELECT group_name FROM user_group WHERE id = %s", (group_id,))
        #group_data = cursor.fetchone()

        #group_name = group_data['group_name'] if group_data else "Unknown"
        #user_data.append([user_name, group_name])

    #cursor.close()
    #conn.close()

    #return {"Message": user_data}, 200



@app.route("/get_users_managers", methods=['GET'])
def get_users_managers():
    client = request.args.get("client")
    company = request.args.get("company")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True, buffered=True)

    cursor.execute(f"USE {client}")

    cursor.execute("SELECT id FROM company WHERE company_name=%s",(company,))
    data=cursor.fetchone()
    
    cursor.execute("SELECT DISTINCT user_name FROM create_user WHERE company_name=%s",(data['id'],))
    data1=cursor.fetchall()

    finalres=[]
    for i in data1:
        cursor.execute("SELECT user_name FROM user WHERE id=%s",(i['user_name'],))
        data2=cursor.fetchone()
        finalres.append(data2['user_name'])

    cursor.close()
    conn.close()
    return({"message": finalres}), 200




@app.route('/select_status', methods=['GET'])
def select_status():

    client = request.args.get('client')

    conn= get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f"USE {client}")

    cursor.execute("SELECT status_name FROM status")
    data=cursor.fetchall()

    if data:
        return ({"message" : data}), 200
    
    return ({"error" : "NO status available"}), 400


@app.route('/select_priority',methods=['GET'])
def select_priority():

    client = request.args.get('client')

    conn=get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(f"USE {client}")
    cursor.execute("SELECT priority_name FROM priority")
    data = cursor.fetchall()

    if data:
        return ({"message" : data}), 200
    
    return ({"error" : "NO priority available"}), 400

@app.route('/create_project', methods = ['PUT'])
def create_project():
    client = request.args.get('client')
    data = request.json
    project_type = data['project_type']
    project_code = data['project_code']
    project = data['project_name']
    start = data['startdate']
    end = data['enddate']
    company = data['company']
    manager = data['manager']
    status = data['status']
    priority = data['priority']

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(f"USE {client}")
    cursor.execute("SELECT id FROM company WHERE company_name=%s",(company,))
    data=cursor.fetchone()
    cursor.execute("SELECT id FROM user WHERE user_name=%s",(manager,))
    data1=cursor.fetchone()
    cursor.execute("SELECT id FROM project_type WHERE name=%s",(project_type,))
    data2=cursor.fetchone()
    cursor.execute("SELECT id FROM status WHERE status_name=%s",(status,))
    data3=cursor.fetchone()
    cursor.execute("SELECT id FROM priority WHERE priority_name=%s",(priority,))
    data4=cursor.fetchone()
    cursor.execute("SELECT user_name FROM user WHERE user_name =%s",(manager,))
    da=cursor.fetchone()

    start_date = datetime.strptime(start, "%Y-%m-%d").date()

    current_date=datetime.now()
    current_date_only=current_date.date()

    if(start_date==current_date_only):
        start=current_date


    if not da:
        return ({"Error" : "NO such user"}), 400
    
    cursor.execute("SELECT id FROM projects WHERE proj_name=%s AND project_type=%s AND proj_company=%s",(project,data2['id'],data['id'],))
    dataunique = cursor.fetchone()

    if dataunique:
        return ({"ERROR" : "Project already created"})

    cursor.execute(
    "INSERT INTO projects (project_type, project_code, proj_name, start_date, end_date, proj_company, proj_manager, status, priority) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
    (data2['id'], project_code, project, start, end, data['id'],data1['id'], data3['id'], data4['id'])
    )
    #cursor.execute("INSERT INTO projects (project_type,project_code,project_name,start_date,end_date,proj_company,proj_manager,status,priority) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)"(project_type,project_code,project,start,end,data['id'],data1['id'],status,priority))

    print(data2['id'], project_code, project, start, end, data['id'],data1['id'], data3['id'], data4['id'])

    return ({"message" : "Project created successfully"})

@app.route("/stakecreation", methods=['POST'])
def stakecreation():

    client=request.json.get('client')
    data=request.get_json()
    project_code = data['project_code']
    project = data['project_name']
    stakeholder=data['stakeholder']
    stakeemail=data['email']
    stakemob=data['mob']
    stakedesig=data['desig']
    stakecomp=data['comp']

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(f"USE {client}")

    cursor.execute("SELECT id FROM projects WHERE project_code=%s AND proj_name=%s",(project_code,project,))
    ddd=cursor.fetchone()
    cursor.execute("INSERT INTO stakeholder (project_id, name, email, mobile, designation, company_name) VALUES (%s,%s,%s,%s,%s,%s)",(ddd['id'],stakeholder,stakeemail,stakemob,stakedesig,stakecomp,))

    print(ddd['id'],stakeholder,stakeemail,stakemob,stakedesig,stakecomp,)

    return ({"message" : "Stakeholder created successfully"})

from datetime import datetime, time


@app.route("/add_proj", methods=['POST'])
def add_proj():
    data = request.json
    client = data["client"]
    company = data["company"]
    manager = data["user"]
    project = data["proj"]
    startdate = data["start"]
    enddate = data["end"]


    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(f"USE {client}")
    cursor.execute("SELECT id FROM company WHERE company_name=%s",(company,))
    data = cursor.fetchone()
    cursor.execute("SELECT id FROM user WHERE user_name=%s",(manager,))
    data1 = cursor.fetchone()
    cursor.execute("SELECT * FROM projects WHERE proj_name=%s AND proj_company=%s",(project, data['id'],))
    dataa = cursor.fetchone()

    if dataa:
        return({"error": "Project already created"}), 400
    
    cursor.execute("INSERT INTO projects (proj_name, start_date, end_date, proj_company, proj_manager) VALUES (%s, %s, %s, %s, %s)", (project,startdate,enddate,data['id'],manager,))
    conn.commit()

    cursor.close()
    conn.close()
    return {"message": "Data Inserted"}, 200

@app.route("/select_proj", methods=['GET'])
def select_proj():
    company = request.args.get('company')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(f"USE {'c1'}")
    cursor.execute("SELECT id FROM company WHERE company_name=%s",(company,))
    data = cursor.fetchone()
    cursor.execute("SELECT proj_name FROM projects WHERE proj_company=%s",(data['id'],))

    data1=cursor.fetchall()

    dd=[]
    for i in data1:
        dd.append(i['proj_name'])

    return ({"message":dd}), 200


@app.route("/select_user", methods=['GET'])
def select_user():
    client = request.args.get('client')  # <-- NEW
    company = request.args.get('company')

    if not client:
        return {"error": "Client not provided"}, 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(f"USE `{client}`")  # Use dynamic DB

    cursor.execute("SELECT id FROM company WHERE company_name = %s", (company,))
    company_data = cursor.fetchone()
    if not company_data:
        return {"error": "Company not found"}, 404

    company_id = company_data['id']

    cursor.execute("SELECT user_name, user_group_id FROM user WHERE company_id = %s", (company_id,))
    users = cursor.fetchall()

    user_data = []

    for user in users:
        user_name = user['user_name']
        group_id = user['user_group_id']

        cursor.execute("SELECT user_group_name FROM user_group WHERE id = %s", (group_id,))
        group_data = cursor.fetchone()

        group_name = group_data['user_group_name'] if group_data else "Unknown"
        user_data.append([user_name, group_name])

    cursor.close()
    conn.close()

    return {"Message": user_data}, 200



@app.route("/create_tasks", methods=['POST'])
def create_tasks():
    data = request.get_json()
    print(f"Data received: {data}")  # Debugging line
    
    # Extract values
    project = data.get('proj_name')
    taskname = data.get('task_name')
    user = data.get('user')
    user_group = data.get('user_group')
    start_date = data.get('startdate')
    end_date = data.get('enddate')
    status = data.get('status')
    priority = data.get('priority')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(f"USE {'c1'}")

    cursor.execute("SELECT id FROM projects WHERE proj_name=%s",(project,))
    data = cursor.fetchone()
    
    cursor.execute("INSERT INTO project_task (project_id,task_name,user,user_group,start_date,end_date,status,priority) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",(data['id'],taskname,user,user_group,start_date,end_date,status,priority,))

    return ({"message": "tasks created successfully"}), 200

@app.route("/get_project_type", methods=['GET'])
def get_project_type():

    client = request.args.get("client")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(f"USE {client}")
    cursor.execute("SELECT name,project_code FROM project_type")
    data = cursor.fetchall()

    if data:
        return ({"message" : data}), 200
    
    return ({"error" : "data unavailable"}), 400
    

@app.route("/get_project_code", methods=['GET'])
def get_project_code():

    client = request.args.get("client")
    project_type = request.args.get("project_type")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(f"USE {client}")
    cursor.execute("SELECT id,project_code FROM project_type WHERE name=%s",(project_type,))
    data = cursor.fetchone()

    if not data:
        return jsonify({"error": "Invalid project type"}), 400
    
    cursor.execute(
        "SELECT project_code FROM projects WHERE project_type = %s AND project_code LIKE %s ORDER BY project_code DESC LIMIT 1",
        (data['id'], f"{data['project_code']}%")
    )

   # cursor.execute("SELECT project_code FROM projects WHERE project_type=%s ORDER BY project_code DESC LIMIT 1",(data['id'],))
    last_code = cursor.fetchone()

    # Remove the prefix from the last project_code string before converting to int

    if last_code:
        last_number_str = last_code['project_code'].replace(data['project_code'], "")
        last_number = int(last_number_str)

        #last_number = int(last_code['project_code']).replace(data['project_code'],"")
        new_number = last_number+1
    else:
        new_number = 1

    new_project_code = f"{data['project_code']}{new_number:03d}"

    return ({"message" : new_project_code})

@app.route('/get_proj', methods=['GET'])
def get_proj():
    client = request.args.get('client')
    company = request.args.get('company')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(f"USE {client}")
    cursor.execute("SELECT id FROM company WHERE company_name=%s",(company,))
    data = cursor.fetchone()
    cursor.execute("SELECT p.id as id, p.project_code as project_code, p.proj_name as proj_name, s.status_name as status, pr.priority_name as priority FROM projects p JOIN status s ON s.id=p.status JOIN priority pr ON pr.id=p.priority WHERE proj_company=%s",(data['id'],))
    data1 = cursor.fetchall()

    print("got Projects")

    return ({"message" : data1}), 200

@app.route('/selectuser', methods=['GET'])
def selectuser():
    client = request.args.get('client')
    company = request.args.get('company')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(f"USE {client}")
    cursor.execute("SELECT id FROM company WHERE company_name=%s",(company,))
    data = cursor.fetchone()
    cursor.execute("SELECT user_name, user_group FROM create_user WHERE company_name=%s",(data['id'],))
    data1=cursor.fetchall()

    combined_data=[]
    for i in data1:
        cursor.execute("SELECT user_name FROM user WHERE id=%s",(i['user_name'],))
        dataa=cursor.fetchone()
        cursor.execute("SELECT user_group_name FROM user_group WHERE id=%s",(i['user_group'],))
        datab=cursor.fetchone()
        combined_data.append({
            'user_name' : dataa['user_name'],
            'user_group' : datab['user_group_name']
        })

    print("User List")
    return ({"message" : combined_data}), 200

@app.route('/addtask', methods=['POST'])
def addtask():
    client = request.args.get('client')
    print(client)
    company = request.args.get('company')
    print(company)
    data=request.get_json()
    project_code=data['project_code']
    print(project_code)
    project_id=data['project_name']
    print(project_id)
    task=data['task_name']
    print(task)
    nature=data['nature_name']
    print(nature)
    desc=data['description']
    print(desc)
    user=data['user']
    print(user)
    usergroup=data['user_group']
    print(usergroup)
    duration=data['duration']
    print(duration)
    start=data['start']
    print(start)
    end=data['end']
    status=data['status']
    print(status)
    priority=data['priority']
    print(priority)
    selected_task=data['select_subtask']
    print(selected_task)
    dependencies=data['dependency_task']
    print(dependencies)
    notes=data['note']

    print("Received data:", data)

    if duration:
        if re.fullmatch(r'(\d+(\.\d+)?\s*(m|min|minute|minutes)\.?|\s*(m|min|minute|minutes)\s*\d+(\.\d+)?)\.?',duration, flags=re.IGNORECASE):
            match = re.search(r'\d+(\.\d+)?', duration)
            duration_number=float(match.group())
            duration_time='minutes'

        elif re.fullmatch(r'(\d+(\.\d+)?\s*(h|hour|hours)\.?|\s*(h|hour|hours)\s*\d+(\.\d+)?)\.?',duration, flags=re.IGNORECASE):
            match = re.search(r'\d+(\.\d+)?', duration)
            duration_number=float(match.group())
            duration_time='hours'

        elif re.fullmatch(r'(\d+(\.\d+)?\s*(mon|month|months)\.?|\s*(mon|month|months)\s*\d+(\.\d+)?)\.?',duration, flags=re.IGNORECASE):
            match = re.search(r'\d+(\.\d+)?', duration)
            duration_number=float(match.group())
            duration_time='months'

        elif re.fullmatch(r'(\d+(\.\d+)?\s*(d|day|days)\.?|\s*(d|day|days)\s*\d+(\.\d+)?)\.?',duration, flags=re.IGNORECASE):
            match = re.search(r'\d+(\.\d+)?', duration)
            duration_number=float(match.group())
            duration_time='days'

        else:
            return ({"error" : "Invalid duration"}), 400
        
    else:
        duration_number=None
        duration_time=None
    
    print("name ", user)
    print("Durstion is: Hii")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    #cursor.execute("INSERT INTO demo (number,duration) VALUES(%s,%s)",(duration_number,duration_time,))

    cursor.execute(f" USE {client}")
    cursor.execute("SELECT id FROM company WHERE company_name=%s",(company,))
    data = cursor.fetchone()

    cursor.execute("SELECT id FROM projects WHERE proj_company=%s AND project_code=%s AND proj_name=%s",(data['id'],project_code,project_id,))
    data1=cursor.fetchone()

    cursor.execute("SELECT id FROM status WHERE status_name=%s",(status,))
    data3=cursor.fetchone()

    cursor.execute("SELECT id FROM priority WHERE priority_name=%s",(priority,))
    data4=cursor.fetchone()

    cursor.execute("SELECT id FROM project_task WHERE project_id=%s AND task_name=%s",(data1['id'],selected_task,))
    data5=cursor.fetchone()

    cursor.execute("SELECT id FROM nature WHERE nature_name=%s",(nature,))
    data7=cursor.fetchone()

    subtask_id = data5['id'] if data5 else None

    cursor.execute("SELECT id FROM project_task WHERE project_id=%s AND task_name=%s",(data1['id'],task,))
    data10=cursor.fetchone()

    if data10:
        return ({"error" : "Task already created"}), 400


    if not data5:
        level=0
    else:
        cursor.execute("SELECT level FROM project_task WHERE id=%s",(data5['id'],))
        data6=cursor.fetchone()
        data6['level']=data6['level']+1
        level=data6['level']

    if not usergroup:
        cursor.execute("SELECT id FROM user WHERE user_name=%s",(user,))
        data2=cursor.fetchone()
        #print("id" ,data2['id'])

        if not data2:
            return jsonify({"message": "User not found"}), 400
        
        cursor.execute("INSERT INTO project_task (project_id, task_name,nature,descriiption,user,start_date,number,duration,status,priority,sub_task,level,notes) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",(data1['id'],task,data7['id'],desc,data2['id'],start,duration_number,duration_time,data3['id'],data4['id'],subtask_id,level,notes,))
        if dependencies!=[]:
            for i in dependencies:
                cursor.execute("SELECT id FROM project_task ORDER BY id DESC LIMIT 1")
                dd=cursor.fetchone()
                cursor.execute("INSERT INTO dependencies (task_id,depends_on_task_id) VALUES (%s,%s)",(dd['id'],i,))
        return({"message" : "Tasks created successfully"})
    
    cursor.execute("SELECT id FROM user_group WHERE user_group_name =%s",(usergroup,))
    datt=cursor.fetchone()
    if datt:
        cursor.execute("INSERT INTO project_task (project_id,task_name,nature,descriiption,user_group,start_date,number,duration,status,priority,sub_task,level,notes) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",(data1['id'],task,data7['id'],desc,datt['id'],start,duration_number,duration_time,data3['id'],data4['id'],subtask_id,level,notes,))
        if dependencies!=[]:
            for i in dependencies:
                cursor.execute("SELECT id FROM project_task ORDER BY id DESC LIMIT 1")
                dd=cursor.fetchone()
                cursor.execute("INSERT INTO dependencies (task_id,depends_on_task_id) VALUES (%s,%s)",(dd['id'],i,))
    
    print("Task ADDED")

    return({"message" : "Task created Successfully"}), 200


@app.route('/addtaskk', methods=['POST'])
def addtaskk():
    client = request.args.get('client')
    company = request.args.get('company')
    pers = request.args.get('pers')
    data=request.get_json()
    if pers == "Personal":
        project_code = data.get('project_code')
        project_id = data.get('project_name')
        task = data.get('task_name')
        nature = data.get('nature_name')
        desc = data.get('description')
        user = data.get('todoleader')

    else:
        project_code = data.get('project_code')
        project_id = data.get('project_name')
        task = data.get('task_name')
        nature = data.get('nature_name')
        desc = data.get('description')
        user = data.get('user', [])  

    print(project_code+"      "+project_id+"     "+task+"      ")


    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute(f" USE {client}")
    cursor.execute("SELECT id FROM company WHERE company_name=%s",(company,))
    data = cursor.fetchone()
    cursor.execute("SELECT id FROM nature WHERE nature_name=%s",(nature,))
    data7=cursor.fetchone()

    print("Received data:", data)

    if(project_id=="No Project"):
        project_id=""
        project_code=""
        status="Active"
        priority="High"
        data1 = {}
        data1['id'] = None
    else:
        cursor.execute("SELECT s.status_name as status, pr.priority_name as priority FROM projects p JOIN status s ON p.status=s.id JOIN " \
        "priority pr ON pr.id=p.priority WHERE p.project_code=%s AND p.proj_name=%s",(project_code, project_id,))
        dataa=cursor.fetchone()
        if dataa:
            status = dataa['status']
            priority = dataa['priority']
        else:
            return jsonify({"error": "Project not found"}), 404
        cursor.execute("SELECT id FROM projects WHERE proj_company=%s AND project_code=%s AND proj_name=%s",(data['id'],project_code,project_id,))
        data1=cursor.fetchone()

    cursor.execute("SELECT id FROM status WHERE status_name=%s",(status,))
    data3=cursor.fetchone()

    cursor.execute("SELECT id FROM priority WHERE priority_name=%s",(priority,))
    data4=cursor.fetchone()
    if data4 is None:
        return {"error": "User not found or invalid input"}, 400


    cursor.execute("SELECT id FROM project_task WHERE project_id=%s AND task_name=%s",(data1['id'],task,))
    data10=cursor.fetchone()
    if data10:
        return ({"error" : "Task already created"}), 400
    
    if pers == "Personal":
        cursor.execute("SELECT id FROM user WHERE email_id=%s",(user,))
        data2=cursor.fetchone()
        print("data1:", data1)
        print("data7:", data7)
        print("data2:", data2)
        print("data3:", data3)
        print("data4:", data4)

    else:
        for i in user:
            cursor.execute("SELECT id FROM user WHERE user_name=%s",(i,))
            ddd=cursor.fetchone()
            cursor.execute("INSERT INTO project_task (project_id, task_name,nature,descriiption,user,status,priority,level) " \
            "VALUES(%s,%s,%s,%s,%s,%s,%s,%s)",(data1['id'],task,data7['id'],desc,ddd['id'],data3['id'],data4['id'],0,))
        return ({"message" : "Data added successfully"})

    cursor.execute("INSERT INTO project_task (project_id, task_name,nature,descriiption,user,status,priority," \
    "level) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)",(data1['id'],task,data7['id'],desc,data2['id'],data3['id'],data4['id'],0))

    print("Task ADDED")

    return({"message" : "Task created Successfully"}), 200




@app.route('/select_nature', methods=['GET'])
def select_nature():

    client = request.args.get('client')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(f"USE {client}")
    cursor.execute("SELECT nature_name FROM nature")
    data = cursor.fetchall()

    return ({"message" : data}), 200

@app.route('/select_for_subtask', methods=['GET'])
def select_for_subtask():
    client=request.args.get('client')
    company=request.args.get('company')
    project_code=request.args.get('project_code')
    project_name=request.args.get('project_name')

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f"USE {client}")
    cursor.execute("SELECT id FROM company WHERE company_name=%s",(company,))
    data=cursor.fetchone()
    cursor.execute("SELECT id FROM projects WHERE project_code=%s AND proj_name=%s AND proj_company=%s",(project_code,project_name,data['id'],))
    data1=cursor.fetchone()

    cursor.execute("SELECT id,task_name FROM project_task WHERE project_id=%s AND status!=4",(data1['id'],))
    data2=cursor.fetchall()

    if not data2:
        return ({"message" : "No task created yet"}), 400

    return ({"message" : data2}), 200


@app.route('/user_signin', methods=['POST'])
def user_signin():

    data = request.get_json()
    email_id = data['email_id']
    password = data['password']
    confirm_pass = data['confirmpassword']

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    #check by email id whether data already present in the user_create table
    client_id=""
    user_name=""
    cursor.execute("SELECT user, client FROM user_create WHERE emailid=%s",(email_id,))
    data1=cursor.fetchone()
    if not data1:
        cursor.execute("SELECT client_name, id FROM clients_check WHERE email_id=%s",(email_id,))
        ddd=cursor.fetchone()
        #if not ddd:
         #   cursor.execute()

        #else:
        client_id=ddd['id']
        user_name=ddd['client_name']
        id=1
    else:
        client_id=data1['client']
        user_name=data1['user']
        id=0


    '''if not data1:
        print("user not present in user_create table")
        #if data not present then check if data present in the user_company table
        cursor.execute("SELECT user_name,company_name,client FROM user_company WHERE email=%s",(email_id,))
        dataa1=cursor.fetchone()

        if not dataa1:
            print("Data not present in user_company")
            #if not present then show that no sign in done yet
            return jsonify({"error" : "NO such User or client present"}), 400
        
        #check data in user_company_signin
        print("Data present in user_company")
        cursor.execute("SELECT id FROM user_company_signin WHERE email_id=%s",(email_id,))
        dataa2=cursor.fetchone()

        if dataa2:
            return({"error" : "Already Signed In"}), 400
        
        if(password==confirm_pass):
            cursor.execute("SELECT id FROM user_signin WHERE password=%s",(password,))
            d=cursor.fetchone()
            cursor.execute("SELECT id FROM user_company_signin WHERE password=%s",(password,))
            dd=cursor.fetchone()
            if not d and not dd:
                cursor.execute("INSERT INTO user_company_signin (user_name,email_id,password,company_name,client) " \
                "VALUES(%s,%s,%s,%s,%s)",(dataa1['user_name'],email_id,password,dataa1['company_name'],dataa1['client'],))
                return ({"message"  : "Sign In Successful!"}), 200
            
            return ({"error" : "Password already exists"}), 400

            '''
    print("user present in user_create table")
    cursor.execute("SELECT id FROM user_signin WHERE email_id=%s",(email_id,))
    data2=cursor.fetchone()

    if data2:
        return({"error" : "Already Signed In"}), 400

    if(password==confirm_pass):
        cursor.execute("SELECT id FROM user_signin WHERE password=%s",(password,))
        d=cursor.fetchone()
        cursor.execute("SELECT id FROM user_company_signin WHERE password=%s",(password,))
        dd=cursor.fetchone()
        if not d and not dd:
            cursor.execute("INSERT INTO user_signin (user_name,email_id,password,client,is_client1_comp2) VALUES(%s,%s,%s,%s,%s)",(user_name,email_id,password,client_id,id))
            return ({"message"  : "Sign In Successful!"}), 200
        
        return ({"error" : "Password already exists"}), 400

    
    return ({"error" : "Sign in Unsuccessful"}), 400

@app.route('/user_login', methods=['POST'])
def user_login():

    data = request.get_json()
    email_id = data['email_id']
    password = data['password']

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT user, client FROM user_create WHERE emailid=%s",(email_id,))
    data1=cursor.fetchone()

    '''if not data1:
        cursor.execute("SELECT id FROM user_company WHERE email=%s",(email_id,))
        data_company=cursor.fetchone()

        if not data_company:
            return jsonify({"error" : "Login unsuccessful"})

        cursor.execute("SELECT id FROM user_company_signin WHERE email_id=%s AND password=%s",(email_id,password,))
        data_company_signin=cursor.fetchone()
'''
    cursor.execute("SELECT id FROM user_signin WHERE email_id=%s AND password=%s",(email_id,password,))
    data2=cursor.fetchone()

    if data2:# or data_company_signin:
        return ({"error" : "Login Successful"}), 200

    return ({"error" : "Login Unsuccessful"}), 400

@app.route('/client_get', methods=['GET'])
def client_get():

    user_email = request.args.get('user')

    print(user_email)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT client FROM user_signin WHERE email_id=%s",(user_email,))
    data = cursor.fetchone()

    #print(f"Client ID from user {user_email}: {data['client']}")

    '''if not data['client']:
        cursor.execute("SELECT client FROM user_company_signin where email_id=%s",(user_email,))
        dd=cursor.fetchone()
        
        if not dd:
            return jsonify({"error": "Client ID is invalid or empty"}), 400    
        
        cursor.execute("SELECT client_name FROM clients_check WHERE id=%s",dd['client'],)
        ddd=cursor.fetchone()
        if not ddd:
            return ({"error" : "Client not present"})
        
        return ({"message" : ddd}), 200
'''
    cursor.execute("SELECT client_name FROM clients_check WHERE id=%s",(data['client'],))
    data2 = cursor.fetchone()

    if not data2:
        return ({"error" : "Client not present"})

    print(data2['client_name'])
    print("CLIENT FOUND")
    return ({"message" : data2}), 200

##################################################################################################################################################


#from flask import Flask, request, jsonify
#from flask_cors import CORS
#import pymysql
#import mysql.connector # type: ignore

#app = Flask(_name_)
#CORS(app)

# Database Connection Function (Modified to accept dynamic DB)
#def create_connection(db_name="new_databases_clients"):
 #   return pymysql.connect(
  #      host='localhost',
   #     user='root',
   #     password='vdipl2025',
   #     database=db_name,  # Use dynamic database name
   #     cursorclass=pymysql.cursors.DictCursor  # Returns results as dictionaries
   # )
'''
@app.route("/", methods=["GET"])
def home():
    return "API is running"
'''




#def create_client_tables(client):
 
 #   try:
  #      conn = create_connection()
   #     cursor = conn.cursor(pymysql.cursors.DictCursor)

    #    cursor.execute(f"USE {client}")
     #   cursor.execute("CREATE TABLE company (id INT AUTO_INCREMENT PRIMARY KEY, company_name VARCHAR(225) NOT NULL UNIQUE, address VARCHAR(225) NOT NULL, state VARCHAR(225) NOT NULL, contact_person VARCHAR(225) NOT NULL, email_id VARCHAR(225) NOT NULL UNIQUE, mobile VARCHAR(225) NOT NULL UNIQUE)")
      #  cursor.execute("CREATE TABLE user_group(id INT AUTO_INCREMENT PRIMARY KEY, user_group_name VARCHAR(225) NOT NULL UNIQUE, company_id INT NOT NULL, FOREIGN KEY(company_id) REFERENCES company(id))")
       # cursor.execute("CREATE TABLE user (id INT AUTO_INCREMENT PRIMARY KEY, user_name VARCHAR(225) NOT NULL, email_id VARCHAR(225) NOT NULL UNIQUE, mobile VARCHAR(225) NOT NULL UNIQUE, company_id INT NOT NULL, user_group_id INT NOT NULL, FOREIGN KEY (company_id ) REFERENCES company(id), FOREIGN KEY(user_group_id) REFERENCES user_group(id))")

        #return True
        
    #except mysql.connector.Error as err:
     #   return False,str(err)

    #finally:
     #   cursor.close()
      #  conn.close()

#--------------------------------------------------------------------------------------------------------------------
#_________________CLIENT VIEW________________


@app.route("/companies_list", methods=['GET'])
def companies_list():

    client=request.args.get('client')

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    cursor.execute("SELECT company_name FROM company")
    data=cursor.fetchall()

    d=[]
    for i in data:
        d.append(i)
    print(d)

    print(data)
    return ({"message" : data}), 200


@app.route("/search_the_value", methods=['GET'])
def search_the_value():

    client=request.args.get('client')
    val=request.args.get('search')

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    print(val)
    search_term = f"%{val}%"

    cursor.execute("SELECT c.company_name as company_name FROM company c JOIN projects p ON c.id=p.proj_company WHERE p.proj_name LIKE %s OR p.project_code LIKE %s",(search_term,search_term,))
    data=cursor.fetchall()

    d=[]
    for i in data:
        d.append(i)
    print(d)

    print(data)
    return ({"message" : data}), 200




@app.route("/projects_list", methods=['GET'])
def projects_list():

    client=request.args.get("client")
    company=request.args.get("company")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")
    cursor.execute("SELECT p.project_code AS code, p.proj_name AS project FROM projects p JOIN company c ON p.proj_company = c.id AND c.company_name=%s",(company,))
    data = cursor.fetchall()

    return ({"message" : data}), 200


@app.route("/task_lists", methods=['GET'])
def task_lists():

    client=request.args.get("client")
    email=request.args.get("email")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    cursor.execute("SELECT id FROM user WHERE email_id=%s",(email,))
    d=cursor.fetchone()

    cursor.execute("SELECT t.id as id, p.project_code as project_type, p.proj_name as proj_name, t.task_name as task_name, t.number as number, " \
    "t.duration as duration, t.descriiption as description, t.task_started as updated, s.status_name as status, pp.priority_name as priority " \
    "FROM projects p JOIN project_task t ON p.id=t.project_id JOIN status s ON t.status=s.id JOIN priority pp ON pp.id=t.priority WHERE " \
    "t.status=2 AND t.user=%s ORDER BY t.priority LIMIT 5",(d['id'],))
    data=cursor.fetchall()

    data1=[]
    for i in data:
        cursor.execute("SELECT depends_on_task_id, task_id FROM dependencies WHERE task_id=%s",(i['id'],))
        dd=cursor.fetchall()
        if not dd:
            data1.append(i)
        else:
            c=0
            for j in dd:
                cursor.execute("SELECT * FROM project_task WHERE id=%s and status NOT IN (1,3,4)",(j['depends_on_task_id'],))
                ddd=cursor.fetchall()
                if ddd:
                    c=0
                    break
                else:
                    c=1

            if c==1:
                data1.append(i)
            
    print(data)

    return ({"message": data1}), 200

@app.route("/task_update", methods=['GET'])
def task_update():

    client=request.args.get('client')
    project=request.args.get('project')
    task=request.args.get('task')
    type=request.args.get('type')
    status=request.args.get('status')

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    cursor.execute("SELECT id FROM projects WHERE proj_name=%s AND project_code=%s",(project,type,))
    data=cursor.fetchone()

    if not data:
        return {"message": "Project not found"}, 404

    # Update task status
    cursor.execute("SELECT id FROM status WHERE status_name=%s",(status,))
    sd=cursor.fetchone()
    cursor.execute("UPDATE project_task SET status=%s WHERE task_name=%s AND project_id=%s",(sd['id'],task, data['id']))
    
    conn.commit()

    return ({"message" : "Updated"}), 200

#################################################333
##################################################333

@app.route("/ttask_lists", methods=['GET'])
def ttask_lists():

    client=request.args.get("client")
    email=request.args.get("email")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    cursor.execute("SELECT id FROM user WHERE email_id=%s",(email,))
    d=cursor.fetchone()

    #getting all the tasks of a particular project
    projects=[]
    cursor.execute("SELECT p.id as pid, p.proj_name as name, p.project_code as code, count(t.task_name) as taskcount FROM projects p JOIN project_task t ON t.project_id=p.id GROUP BY p.id, p.priority " \
    "ORDER BY p.priority ASC, taskcount DESC")
    dd=cursor.fetchall()

    for i in dd:
        projects.append({
        "proj_id":i['pid'],
        "proj_name":i['name'],
        "task":[]
        })


    cursor.execute("SELECT t.id as id, t.project_id as proj_id, p.project_type as project_type, p.proj_name as proj_name, t.task_name as task_name, t.number as number, t.duration as duration," \
    " s.status_name as status, pp.priority_name as priority FROM projects p JOIN project_task t ON p.id=t.project_id JOIN status s ON t.status=s.id " \
    "JOIN priority pp ON pp.id=t.priority WHERE t.status IN (1,2,3) AND t.user=%s ORDER BY t.priority",(d['id'],))
    data=cursor.fetchall()

    data1=[]
    for i in data:
        cursor.execute("SELECT depends_on_task_id, task_id FROM dependencies WHERE task_id=%s",(i['id'],))
        dd=cursor.fetchall()
        if not dd:
            allow=True
            data1.append(i)
        else:
            c=0
            for j in dd:
                cursor.execute("SELECT * FROM project_task WHERE id=%s and status NOT IN (1,3,4)",(j['depends_on_task_id'],))
                ddd=cursor.fetchall()
                if ddd:
                    allow=False
                    c=0
                    break
                else:
                    c=1

            if c==1:
                allow=True
                data1.append(i)

        if allow:
            for proj in projects:
                if i['proj_id']==proj['proj_id']:
                    proj['task'].append(i)
        
            
    print(data)



    return ({"message": projects}), 200

#################################################################
###################################################################



@app.route("/client_view_task_lists", methods=['GET'])
def client_view_task_lists():

    client=request.args.get("client")
    email=request.args.get("email")
    company=request.args.get("company")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    cursor.execute("SELECT id FROM company WHERE company_name=%s",(company,))
    comp=cursor.fetchone()
    print("HHHHHHHHHHHHHHHHHHHiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii")
    print(comp)

    #getting all the tasks of a particular project
    projects=[]
    cursor.execute("SELECT p.id as pid, p.proj_name as name, p.project_code as code, count(t.task_name) as taskcount FROM projects p JOIN project_task t ON t.project_id=p.id WHERE p.proj_company=%s GROUP BY p.id, p.priority " \
    "ORDER BY p.priority ASC, taskcount DESC",(comp['id'],))

    dd=cursor.fetchall()

    for i in dd:
        projects.append({
        "proj_id":i['pid'],
        "proj_name":i['name'],
        "task":[]
        })


    cursor.execute("SELECT t.id as id, t.project_id as proj_id, p.project_code as project_type, p.proj_name as proj_name, t.task_name as task_name, t.number as number, t.duration as duration," \
    " s.status_name as status, pp.priority_name as priority FROM projects p JOIN project_task t ON p.id=t.project_id JOIN status s ON t.status=s.id " \
    "JOIN priority pp ON pp.id=t.priority WHERE t.status IN (1,2,3) ORDER BY t.priority")
    data=cursor.fetchall()

    data1=[]
    for i in data:
        cursor.execute("SELECT depends_on_task_id, task_id FROM dependencies WHERE task_id=%s",(i['id'],))
        dd=cursor.fetchall()
        if not dd:
            allow=True
            data1.append(i)
        else:
            c=0
            for j in dd:
                cursor.execute("SELECT * FROM project_task WHERE id=%s and status NOT IN (1,3,4)",(j['depends_on_task_id'],))
                ddd=cursor.fetchall()
                if ddd:
                    allow=False
                    c=0
                    break
                else:
                    c=1

            if c==1:
                allow=True
                data1.append(i)

        if allow:
            for proj in projects:
                if i['proj_id']==proj['proj_id']:
                    proj['task'].append(i)
        
            
    print(data)



    return ({"message": projects}), 200

############################################################
#############################################################


@app.route("/client_view_task_lists_per_proj", methods=['GET'])
def client_view_task_lists_per_proj():

    client=request.args.get("client")
    email=request.args.get("email")
    company=request.args.get("company")
    project=request.args.get("project")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    cursor.execute("SELECT id FROM company WHERE company_name=%s",(company,))
    comp=cursor.fetchone()

    #getting all the tasks of a particular project
    projects=[]
    cursor.execute("SELECT p.id as pid, p.proj_name as name, p.project_code as code, count(t.task_name) as taskcount FROM projects p JOIN project_task t ON t.project_id=p.id WHERE p.proj_company=%s AND p.project_code=%s GROUP BY p.id, p.priority " \
    "ORDER BY p.priority ASC, taskcount DESC",(comp['id'],project,))

    dd=cursor.fetchall()

    for i in dd:
        projects.append({
        "proj_id":i['pid'],
        "proj_name":i['name'],
        "task":[]
        })


    cursor.execute("SELECT t.id as id, t.project_id as proj_id, p.project_code as project_type, p.proj_name as proj_name, t.task_name as task_name, t.number as number, t.duration as duration, t.descriiption as description, " \
    " s.status_name as status, pp.priority_name as priority, u.user_name as user_name FROM projects p JOIN project_task t ON p.id=t.project_id JOIN status s ON t.status=s.id " \
    "JOIN priority pp ON pp.id=t.priority JOIN user u ON u.id=t.user WHERE t.status IN (1,2,3) ORDER BY t.priority")
    data=cursor.fetchall()

    data1=[]
    for i in data:
        cursor.execute("SELECT depends_on_task_id, task_id FROM dependencies WHERE task_id=%s",(i['id'],))
        dd=cursor.fetchall()
        if not dd:
            allow=True
            data1.append(i)
        else:
            c=0
            for j in dd:
                cursor.execute("SELECT * FROM project_task WHERE id=%s and status NOT IN (1,3,4)",(j['depends_on_task_id'],))
                ddd=cursor.fetchall()
                if ddd:
                    allow=False
                    c=0
                    break
                else:
                    c=1

            if c==1:
                allow=True
                data1.append(i)

        if allow:
            for proj in projects:
                if i['proj_id']==proj['proj_id']:
                    proj['task'].append(i)
        
            



    return ({"message": projects}), 200




################################################333333333333
################################################3333333333333

@app.route("/company_task_lists", methods=['GET'])
def company_task_lists():

    client=request.args.get("client")
    email=request.args.get("email")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    cursor.execute("SELECT id FROM user WHERE email_id=%s",(email,))
    d=cursor.fetchone()

    cursor.execute("SELECT p.id, count(t.task_name) as taskcount FROM projects p JOIN project_task t ON t.project_id=p.id GROUP BY p.id, p.priority " \
    "ORDER BY p.priority ASC, taskcount DESC")
    dd=cursor.fetchall()

    answer=[]
    for i in dd:
        cursor.execute("SELECT t.id as id, p.project_type as project_type, p.proj_name as proj_name, t.task_name as task_name, t.number as " \
        "number, t.duration as duration, s.status_name as status, pp.priority_name as priority FROM projects p JOIN project_task t ON p.id=t.project_id " \
        "JOIN status s ON t.status=s.id JOIN priority pp ON pp.id=t.priority WHERE t.status=2 AND t.user=%s AND t.project_id=%s ORDER BY t.priority",(d['id'],i['id'],))
        finalll=cursor.fetchall()
        for j in finalll:
            data1=[]
            cursor.execute("SELECT depends_on_task_id, task_id FROM dependencies WHERE task_id=%s",(j['id'],))
            dd=cursor.fetchall()
            if not dd:
                data1.append(i)
            else:
                c=0
                for k in dd:
                    cursor.execute("SELECT * FROM project_task WHERE id=%s and status NOT IN (1,3,4)",(k['depends_on_task_id'],))
                    ddd=cursor.fetchall()
                    if ddd:
                        c=0
                        break
                    else:
                        c=1

                if c==1:
                    data1.append(j)
            answer.append(data1)

    return ({"message": answer}), 200



    '''cursor.execute("SELECT t.id as id, p.project_type as project_type, p.proj_name as proj_name, t.task_name as task_name, t.number as number, t.duration as duration," \
    " s.status_name as status, pp.priority_name as priority FROM projects p JOIN project_task t ON p.id=t.project_id JOIN status s ON t.status=s.id " \
    "JOIN priority pp ON pp.id=t.priority WHERE t.status=2 AND t.user=%s ORDER BY t.priority",(d['id'],))
    data=cursor.fetchall()'''

    '''data1=[]
    for i in finaldt:
        cursor.execute("SELECT depends_on_task_id, task_id FROM dependencies WHERE task_id=%s",(i['id'],))
        dd=cursor.fetchall()
        if not dd:
            data1.append(i)
        else:
            c=0
            for j in dd:
                cursor.execute("SELECT * FROM project_task WHERE id=%s and status NOT IN (1,3,4)",(j['depends_on_task_id'],))
                ddd=cursor.fetchall()
                if ddd:
                    c=0
                    break
                else:
                    c=1

            if c==1:
                data1.append(i)
            
    print(finaldt)

    return ({"message": data1}), 200'''

##############################################################33
#################################################################


@app.route("/task_according_to_proj", methods=['GET'])
def task_according_to_proj():

    client=request.args.get("client")
    company=request.args.get("company")
    project=request.args.get("project")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    cursor.execute("SELECT p.id as id FROM projects p JOIN company c ON c.id=p.proj_company WHERE c.company_name=%s AND p.project_code=%s",(company,project,))
    data=cursor.fetchone()

    if not data:
        return {"message": []}, 200

    print(data['id'])
    #cursor.execute("CREATE VIEW view1 AS SELECT task_name, descriiption, user, number, duration, status, " \
    #"priority, sub_task, level FROM  project_task WHERE project_id=%s ORDER BY level",(data['id']))
    '''cursor.execute(f"""
    CREATE OR REPLACE VIEW view1 AS 
    SELECT task_name, descriiption, user, number, duration, status, priority, sub_task, level 
    FROM project_task 
    WHERE project_id = {data['id']} 
    ORDER BY level
""")'''


    #cursor.execute("SELECT task_name, level FROM view1")
    
    #data1=cursor.fetchall()

    data1=fetch_tasks_recursively(cursor, data['id'])

    return ({"message" : data1})

'''
def fetch_tasks_recursively(cursor, project_id, parent=None, level=0):
    if parent is None:
        cursor.execute("""
            SELECT task_name, sub_task, level FROM project_task 
            WHERE project_id = %s AND (sub_task IS NULL OR sub_task = '')
            ORDER BY level
        """, (project_id,))
    else:
        cursor.execute("""
            SELECT task_name, sub_task, level FROM project_task 
            WHERE project_id = %s AND sub_task = %s
            ORDER BY level
        """, (project_id, parent))

    tasks = []
    results = cursor.fetchall()
    for row in results:
        row['level'] = level
        tasks.append(row)
        # Recurse into children
        children = fetch_tasks_recursively(cursor, project_id, row['task_name'], level + 1)
        tasks.extend(children)
    return tasks
    '''


def fetch_tasks_recursively(cursor, project_id, parent_id=None, level=0):
    if parent_id is None:
        cursor.execute("""
            SELECT id, task_name, sub_task, level, status, no_timer
            FROM project_task 
            WHERE project_id = %s AND sub_task IS NULL
            ORDER BY task_name
        """, (project_id,))
    else:
        cursor.execute("""
            SELECT id, task_name, sub_task, level, status, no_timer
            FROM project_task 
            WHERE project_id = %s AND sub_task = %s
            ORDER BY task_name
        """, (project_id, parent_id))

    tasks = []
    rows = cursor.fetchall()
    for row in rows:
        task = {
            "id": row["id"],
            "task_name": row["task_name"],
            "sub_task": row["sub_task"],
            "level": level,  # Override DB level if needed
            "status": row["status"],
            "timer": row["no_timer"]
        }
        tasks.append(task)
        children = fetch_tasks_recursively(cursor, project_id, parent_id=row["id"], level=level + 1)
        tasks.extend(children)
    return tasks

@app.route("/progress_of_tasks", methods=['GET']) 
def progress_of_tasks():
    client = request.args.get("client")
    company = request.args.get("company")
    project = request.args.get("project")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(f"USE {client}")

    cursor.execute("""
        SELECT p.id as id FROM projects p
        JOIN company c ON c.id = p.proj_company
        WHERE c.company_name = %s AND p.project_code = %s
    """, (company, project))
    
    data = cursor.fetchone()
    if not data:
        return {"message": []}, 200

    all_tasks = fetch_count_of_tasks_recursively(cursor, data['id'])

    if not all_tasks:
        return {"message": []}, 200

    tasks_progress = []
    current_parent = all_tasks[0]['task_name']
    completed = 0
    total = 0
    if(all_tasks[0]['status']==4 and all_tasks[0]['timer']!=1):
        completed=completed+1
        total=total+1

    for i in all_tasks[1:]:
        if i['level'] != 0:
            if(i.get('status') == 4 and i.get('timer') != 1):  # assuming 4 means "completed"
                completed += 1
            total += 1
        else:
            # new top-level task starts, calculate progress of previous
            progress = (completed / total) if total > 0 else 0
            tasks_progress.append({
                "task_name": current_parent,
                "progress": round(progress, 2),
                "user_name": i['user_name'],
                "email": i['email'],
                "level": i['level'],
                "status": i['status']
            })
            # reset counters for new task
            current_parent = i['task_name']
            completed = 0
            total = 0
            if(i['status']==4 and i['timer'] !=1 ):
                completed=completed+1
                total=total+1

    # final task group progress
    progress = (completed / total) if total > 0 else 0
    tasks_progress.append({
        "task_name": current_parent,
        "progress": round(progress, 2),
        "user_name": i['user_name'],
        "email": i['email'],
        "level": i['level'],
        "status": i['status']

    })

    print(tasks_progress)

    return {"message": tasks_progress}, 200

'''
@app.route("/progress_of_tasks", methods=['GET'])
def progress_of_tasks():

    client=request.args.get("client")
    company=request.args.get("company")
    project=request.args.get("project")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    cursor.execute("SELECT p.id as id FROM projects p JOIN company c ON c.id=p.proj_company WHERE c.company_name=%s AND p.project_code=%s",(company,project,))
    data=cursor.fetchone()

    if not data:
        return {"message": []}, 200

    print(data['id'])
    
    data1=fetch_count_of_tasks_recursively(cursor, data['id'])
    tasks=[]
    first_row=data1[0]
    count=0
    name=first_row['task_name']
    total_c=0
    data1=data1[1:]
    for i in data1:
        if(i['level']!=0):
            if(i['status']==4):
                count=count+1
            total_c=total_c+1
        if(i['level']==0):
            final_ans=(count/total_c)*100
            task={
                "task_name": name,
                "progress": final_ans
            }
            tasks.append(task)
            count=0
            total_c=0
            continue
    final_ans=(count/total_c)*100
    task={
            "task_name": name,
        "progress": final_ans
    }
    tasks.append(task)
    count=0
    total_c=0
    return tasks
'''

def fetch_count_of_tasks_recursively(cursor, project_id, parent_id=None, level=0):
    if parent_id is None:
        cursor.execute("""
            SELECT t.id as id, t.task_name as task_name, t.sub_task as sub_task, t.level as level, t.status as status, 
            u.user_name as user_name, u.email_id as email,t.no_timer as no_timer
            FROM project_task t LEFT JOIN user u ON t.user=u.id
            WHERE t.project_id = %s AND t.sub_task IS NULL
            ORDER BY t.task_name
        """, (project_id,))
    else:
        cursor.execute("""
            SELECT t.id as id, t.task_name as task_name, t.sub_task as sub_task, t.level as level, t.status as status, 
             u.user_name as user_name, u.email_id as email,t.no_timer as no_timer
            FROM project_task t LEFT JOIN user u ON t.user=u.id
            WHERE t.project_id = %s AND t.sub_task = %s
            ORDER BY t.task_name
        """, (project_id, parent_id))

    tasks = []
    rows = cursor.fetchall()
    for row in rows:
        task = {
            "id": row["id"],
            "task_name": row["task_name"],
            "sub_task": row["sub_task"],
            "level": level,  # Override DB level if needed
            "status": row["status"],
            "user_name": row['user_name'],
            "email": row['email'],
            "timer": row['no_timer']
        }
        tasks.append(task)
        children = fetch_count_of_tasks_recursively(cursor, project_id, parent_id=row["id"], level=level + 1)
        tasks.extend(children)
    return tasks


@app.route("/users_list", methods=["GET"])
def users_list():

    print("HIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIII Entered HERE")

    client=request.args.get("client")
    
    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client} ")

    cursor.execute("SELECT user_name, email_id FROM user")

    data=cursor.fetchall()

    print("data sent !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")

    return ({"message" : data})


@app.route("/check_login", methods=["POST"])
def check_login():

    data = request.get_json()
    email_id = data.get("email_id")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute("SELECT id FROM clients_check WHERE email_id=%s",(email_id,))
    data=cursor.fetchone()
    if data:
        return ({"name" : "Client"})
    
    else:
        cursor.execute("SELECT id FROM user_create WHERE emailid=%s",(email_id,))
        data=cursor.fetchone()
        if data:
            return ({"name" : "User"})
        
        else:
            return ({"error" : "Wrong email id"}), 400



@app.route("/get_clientt", methods=['GET'])
def get_clientt():

    email=request.args.get("email")
    text_form=request.args.get("textform")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    if text_form=="Client":
        cursor.execute("SELECT client_name FROM clients_check WHERE email_id=%s",(email,))
        data=cursor.fetchone()
        return ({"client" : data['client_name']})
    
    else:
        cursor.execute("SELECT c.client_name as client_name FROM clients_check c JOIN user_create u ON u.client=c.id WHERE u.emailid=%s",(email,))
        data=cursor.fetchone()
        if data:
            return ({"client" : data['client_name']})
        else:
            return {"error": "Client not found"}, 404
        
        
@app.route("/user_working_on_all_projects", methods=['GET'])
def user_working_on_all_projects():

    client=request.args.get("client")
    project=request.args.get("project")
    type=request.args.get("type")
    user=request.args.get("name")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    cursor.execute("SELECT DISTINCT p.project_code as code, p.proj_name as pname FROM projects p JOIN project_task t ON p.id=t.project_id JOIN " \
    "user u ON t.user=u.id WHERE u.user_name=%s AND p.proj_name<>%s AND p.project_code<>%s",(user,project,type,))
    data=cursor.fetchall()

    final_data=[]

    for i in data:

        cursor.execute("SELECT t.task_name as task FROM project_task t JOIN projects p ON p.id=t.project_id JOIN user u ON u.id=t.user WHERE " \
        "p.proj_name=%s AND p.project_code=%s AND u.user_name=%s",(i['pname'],i['code'],user,))
        data1=cursor.fetchall()
        task=[]
        for j in data1:
            task.append(j['task'])

        final_data.append({
            'proj_name' : i['pname'],
            'task_name' : task
        })

    return ({"message" : final_data})


@app.route("/all_bugs_data", methods=['GET'])
def all_bugs_data():

    client=request.args.get("client")
    email=request.args.get("email")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    cursor.execute("SELECT id FROM user WHERE email_id=%s",(email,))
    data=cursor.fetchone()

    cursor.execute("SELECT t.task_name as tname, p.project_code as code, p.proj_name as pname, t.number as num, t.duration as duration, t.descriiption as description, " \
    "s.status_name as status, pr.priority_name as priority FROM project_task t JOIN projects p ON p.id=t.project_id JOIN status s ON s.id=t.status" \
    " JOIN priority pr ON pr.id=t.priority WHERE t.nature=1 AND t.user=%s AND t.status=2 ORDER BY t.priority",(data['id'],))

    dataa=cursor.fetchall()

    if not data:
        return ({"error" : "No such data found"}), 400
    
    return ({"message" : dataa})

@app.route("/start_timer", methods=['GET'])
def start_timer():

    client=request.args.get("client")
    project=request.args.get("proj")
    code=request.args.get("code")
    task=request.args.get("task")
    email=request.args.get("email")

    conn=get_db_connection()
    cursor=request.args.get(dictionary=True)

    cursor.execute(f" USE {client}")
    now=datetime.now().strftime('%y-%m-%d %H:%M:%S')
    cursor.execute("SELECT id FROM project WHERE project_code=%s AND proj_name=%s",(code, project,))
    data=cursor.fetchone()
    cursor.execute("SELECT id FROM user WHERE email_id=%s",(email,))
    d=cursor.fetchone()
    cursor.execute("UPDATE project_task t SET start_date=%s WHERE project_id=%s AND task_name=%s AND user=%s",(now,data['id'], task, d['id'],))
    print("HIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIII DONEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEE")
    conn.commit()

    return ({"message" : "Updation done"})

@app.route("/timer_update", methods=['GET'])
def timer_update():

    client=request.args.get("client")
    project=request.args.get("project")
    code=request.args.get("code")
    task=request.args.get("task")
    email=request.args.get("email")
    update=request.args.get("update")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute(f" USE {client}")

    duration=0

    if update=="Started":
        now=datetime.now().strftime('%y-%m-%d %H:%M:%S')
        cursor.execute("SELECT id FROM projects WHERE project_code=%s AND proj_name=%s",(code, project,))
        data=cursor.fetchone()
        cursor.execute("SELECT id FROM user WHERE email_id=%s",(email,))
        d=cursor.fetchone()
        cursor.execute("UPDATE project_task t SET start_date=%s, end_date=%s, task_started='Started' WHERE project_id=%s AND task_name=%s AND user=%s",(now,now,data['id'], task, d['id'],))
        #print("HIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIII DONEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEE")
        conn.commit()
        return ({"message" : "Update done task started"})

    elif update=="Paused":
        cursor.execute("SELECT t.end_date as start, t.id as id, t.duration_needed as dura FROM project_task t JOIN projects p ON p.id=t.project_id WHERE t.task_name=%s " \
        "AND p.project_code=%s AND p.proj_name=%s",(task,code,project,))
        taskdata=cursor.fetchone()
        now=datetime.now()
        print(taskdata)
        if taskdata:
            start = taskdata['start']
            
            # Convert string to datetime only if it's not already a datetime object
            if isinstance(start, str):
                try:
                    startdate = datetime.strptime(start, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    return {"error": f"Invalid datetime format: {start}"}, 500
            else:
                startdate = start
        else:
            return {"error": "No task data found for the provided parameters"}, 404
        
        if taskdata['dura'] is None:
            taskdata['dura']=0.0
        duration = float(taskdata['dura']) + (now - startdate).total_seconds()
        cursor.execute("SELECT id FROM projects WHERE project_code=%s AND proj_name=%s",(code,project,))
        data=cursor.fetchone()
        cursor.execute("UPDATE project_task SET duration_needed=%s, end_date=%s, task_started='Paused' WHERE task_name=%s AND project_id=%s",(duration,now,task,data['id'],))
        conn.commit()
        return ({"message" : "Update done task paused"})

    elif update=="Restarted":
        cursor.execute("SELECT t.end_date as endd, t.id as id FROM project_task t JOIN projects p ON p.id=t.project_id WHERE t.task_name=%s " \
        "AND p.project_code=%s AND p.proj_name=%s",(task,code,project,))
        taskdata=cursor.fetchone()
        end_d=taskdata['endd']
        now=datetime.now()
        cursor.execute("SELECT id FROM projects WHERE project_code=%s AND proj_name=%s",(code,project,))
        data=cursor.fetchone()
        cursor.execute("UPDATE project_task SET end_date=%s, task_started='Restarted' WHERE task_name=%s AND project_id=%s",(now,task,data['id'],))
        conn.commit()
        return ({"message" : "Update done task restarted"})

    else:
        return({"Error" : "No Updated Yet"})
    

@app.route("/auto_allocate_user", methods=['GET'])
def auto_allocate_user():

    loginuser=request.args.get("loginuser")
    comp=request.args.get("company")
    proj=request.args.get("projname")
    code=request.args.get("projcode")
    task=request.args.get("task")
    user_g=request.args.get("group")

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute("SELECT client_name FROM clients_check WHERE email_id=%s",(loginuser,))
    data=cursor.fetchone()
    if not data:
        return({"error" : "No client"})
    cursor.execute(f" USE {data['client_name']}")
    if not user_g:
        return ({"error" : "No user group selected"})
    cursor.execute("SELECT id FROM user_group WHERE user_group_name=%s",(user_g,))
    data1=cursor.fetchone()
    cursor.execute("SELECT id FROM company WHERE company_name=%s",(comp,))
    compdata=cursor.fetchone()
    cursor.execute("SELECT u.id as id, u.user_name as name, u.email_id as emailid FROM user u JOIN create_user c ON u.id=c.user_name WHERE " \
    "c.company_name=%s AND c.user_group=%s",(compdata['id'],data1['id'],))
    usernamedata=cursor.fetchall()
    mincount=20
    main_id=0
    main_sum=5000
    for i in usernamedata:
        cursor.execute("SELECT number, duration FROM project_task WHERE user=%s",(i['id'],))
        user_duration=cursor.fetchall()
        sum=0
        for j in user_duration:
            if(j['number']!=None):
                if j['duration']=="hours":
                    sum=sum+j['number']*60
                elif j['duration']=="minutes":
                    sum=sum+j['number']
                elif j['duration']=="days":
                    sum=sum+j['number']*24*60
                else:
                    sum=sum+j['number']*30*24*60
        print("SUM IS ")
        print(sum)
        cursor.execute("SELECT COUNT(task_name) as nooftask FROM project_task WHERE user=%s AND status!=4",(i['id'],))
        dd=cursor.fetchone()
        if(dd['nooftask']<mincount and sum<main_sum):
            main_sum=sum
            mincount=dd['nooftask']
            main_id=i['id']

    cursor.execute("SELECT id FROM projects WHERE project_code=%s and proj_name=%s",(code,proj,))
    dddd=cursor.fetchone()
    cursor.execute("UPDATE project_task SET user=%s WHERE project_id=%s AND task_name=%s",(main_id,dddd['id'],task,))
    print(f"usergroup {data1['id']}")
    print(f"comapny {compdata['id']}")
    #print(f"user name {usernamedata['id']}")
    print(task)
    print(f"taskcount {dd['nooftask']}")
    print(dddd['id'])
    print(main_sum)
    return({"message" : "Task assigned successfully"})



# Start the Flask application
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)
                   