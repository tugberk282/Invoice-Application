import tkinter as tk
from tkinter import Label, Entry, Button, messagebox
from tkinter import ttk 
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.sql import column
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, String, DateTime, func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import Table, Column, Integer, String, MetaData
from sqlalchemy import Text
from sqlalchemy import text
from fpdf import FPDF
from tkinter import Tk, filedialog
from datetime import datetime
import requests
import os
import sys
import json
import getpass
from tkcalendar import Calendar
from decimal import Decimal
from PIL import ImageTk, Image
from urllib.request import urlopen
from io import BytesIO


start_date_input = ""
end_date_input = ""
all_data_start_date_input = ""
all_data_end_date_input = ""
selected_assignment = ""
api_command_url = ""
agg_data_df = pd.DataFrame()
all_data_agg_data_df= pd.DataFrame()
invoice_factor_df= pd.DataFrame()
sum_df= pd.DataFrame()
all_data_sum_df= pd.DataFrame()



Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    username = Column(String, primary_key=True)
    password = Column(String)
    last_login = Column(DateTime, server_default=func.now())
    
    
    def __init__(self, username, password,last_login):
        self.username = username
        self.password = password
        self.last_login = last_login

def login():
    username = username_entry.get()
    password = password_entry.get()

    global sqlserver
    sqlserver ='PBT2BMS\SQLEXPR2019SVC' 
    sqldatabase ='LoginTestDB' 
    sqlusername ='Verticalla' 
    sqlpassword ='SqlSVC12345' 
    sqldriver ='SQL Server Native Client 11.0'
   
  
    connection_string = f'mssql://{sqlusername}:{sqlpassword}@{sqlserver}/{sqldatabase}?driver={sqldriver}'
    try:
        engine = create_engine(connection_string)
        Base.metadata.create_all(engine)
        Session = sessionmaker(bind=engine)
        session = Session()
    
        # Query the database to check if the username and password match
        user = session.query(User).filter_by(username=username, password=password).first()
    
        if user is not None:
            user.last_login = datetime.utcnow()
            session.commit()
            messagebox.showinfo("Login", "Login successful!")
            loginwindow.destroy()  # Close the login window
            open_table_window(engine,Session)
        else:
            messagebox.showerror("Login Error", "Invalid username or password!")
    except SQLAlchemyError:
        messagebox.showwarning("Connection Error", "An error occurred during login. Please check your connection to the server.")


def open_table_window(engine,session):
    global agg_data_df
    # url for login page and payload for login info
    apiurl = "http://192.168.20.105/VisionCenterApiService/api/Login"
    global api_command_url
    api_command_url = "http://192.168.20.105/VisionCenterApiService/api/"
    apipayload = {
        "Login": "API_Test",
        "Password": "Passw0rd",
        "action": "/VisionCenterApiService/Login",
        "input type": "submit"
    }
    

    
    def setup_get_from_sql(engine,session):

        # Create a session object
        session = session()

        # Fetch the data from the SQL table
        table_name = "filter_names"
        column_name = "filter_name"
        query = text(f"SELECT {column_name} FROM {table_name}")
        result = session.execute(query).fetchall()

           # Assign values to entry widgets
        for i, row in enumerate(result):
            value = row[0]
            value = value.replace("(", "")  # Remove the parentheses
            value = value.replace(")", "")  # Remove the parentheses
            value = value.replace(",", "")  # Remove the parentheses
            value = value.replace("'", "")  # Remove single quotes
            if i == 0:
                counter_entry.delete(0, tk.END)
                counter_entry.insert(tk.END, value)
            elif i == 1:
                water_entry.delete(0, tk.END)
                water_entry.insert(tk.END, value)
            elif i == 2:
                electric_entry.delete(0, tk.END)
                electric_entry.insert(tk.END, value)
            elif i == 3:
                gas_entry.delete(0, tk.END)
                gas_entry.insert(tk.END, value)
            elif i == 4:
                caloriemeter_hot_entry.delete(0, tk.END)
                caloriemeter_hot_entry.insert(tk.END, value)
            elif i == 5:
                caloriemeter_cold_entry.delete(0, tk.END)
                caloriemeter_cold_entry.insert(tk.END, value)

        # Close the session
        session.close() 

    def setup_post_to_sql(engine, session):
        
        if counter_entry.get() == "":
            messagebox.showinfo('Error', 'Values cannot be empty.')
        else: 
         counter_filter = counter_entry.get()

        if water_entry.get() == "":
            messagebox.showinfo('Error', 'Values cannot be empty.')
        else: 
         water_filter = water_entry.get()

        if gas_entry.get() == "":
            messagebox.showinfo('Error', 'Values cannot be empty.')
        else: 
         gas_filter = gas_entry.get()

        if electric_entry.get() == "":
            messagebox.showinfo('Error', 'Values cannot be empty.')
        else: 
         electric_filter = electric_entry.get()

        if caloriemeter_cold_entry.get() == "":
            messagebox.showinfo('Error', 'Values cannot be empty.')
        else: 
         caloriemeter_cold_filter = caloriemeter_cold_entry.get()

        if caloriemeter_hot_entry.get() == "":
            messagebox.showinfo('Error', 'Values cannot be empty.')
        else: 
         caloriemeter_hot_filter = caloriemeter_hot_entry.get()

        
        filters_pairs = [
            (counter_filter,"counter_filter"),
            (water_filter,"water_filter"),
            (electric_filter,"electric_filter"),
            (gas_filter,"gas_filter"),
            (caloriemeter_hot_filter,"caloriemeter_hot_filter"),
            (caloriemeter_cold_filter,"caloriemeter_cold_filter"),
        ]

        # Create a dictionary to hold the label-value pairs
        filters_pairs_data = {"filter_name": [], "filter_type": []}

        # Retrieve values from the text boxes and populate the dictionary
        for filter_name, filter_type in filters_pairs:
            filters_pairs_data["filter_name"].append(filter_name)
            filters_pairs_data["filter_type"].append(filter_type)

        # Create a DataFrame from the dictionary
        filters_df = pd.DataFrame(filters_pairs_data)

        # Define the table name and column names
        table_name = "filter_names"
        column_names = ["filter_name","filter_type"]

        try:
            # Insert the DataFrame into the SQL table
            filters_df.to_sql(table_name, con=engine, if_exists="replace", index=False)

            # Show a success message box
            messagebox.showinfo('Success', 'Values stored in SQL table.')
        except Exception as e:
            # Show an error message box
            messagebox.showerror('Error', f'Failed to store values in SQL table: {str(e)}')

    def sayac_api_populate_table(tree):
        #gets the filters from sql first

        # Fetch the data from the SQL table
        table_name = "filter_names"
        column_name = "filter_name"
        query = f"SELECT {column_name} FROM {table_name}"
        filters_df = pd.read_sql(query, con=engine)

        filter_names = filters_df['filter_name'].tolist()
        counter_filter, water_filter, electric_filter, gas_filter, caloriemeter_hot_filter, caloriemeter_cold_filter = filter_names


        tree.delete(*tree.get_children())  # Clear existing table data

        with requests.Session() as s:
            loginresponse = s.post(apiurl, data=apipayload)
            #filters the dataobject by name in the api commmand url
            response = s.get(api_command_url+"DataObjectList?options.type=ObjectName&options.value="+counter_filter+"&options.includeInactive=false&options.pageNumber=1&options.itemsPerPage=100000000")
            data = response.json()['Objects']  # Extract the 'Items' list from the response
            # Remove the "Connection" key from each item in data
            for item in data:
                item.pop("IsActive", None)
                item.pop("BindingType", None)
                item.pop("ObjectType", None)
                item.pop("Connection", None)
                item.pop("ConnectionDescription", None)
                item.pop("Device", None)
                item.pop("DeviceDescription", None)
                item.pop("Unit", None)
                item.pop("AlarmConditionsEnabled", None)
                item.pop("Guid", None)
                item.pop("StateTextValues", None)
            
            # Assuming filtered_data is a list
            filtered_data = pd.DataFrame(data)
            

            # Apply the if-else conditions
            filtered_data.loc[filtered_data['Name'].str.contains(electric_filter), 'Category'] = 'Electric'
            filtered_data.loc[filtered_data['Name'].str.contains(gas_filter), 'Category'] = 'Gas'
            filtered_data.loc[filtered_data['Name'].str.contains(caloriemeter_hot_filter), 'Category'] = 'Calorie Meter Hot'
            filtered_data.loc[filtered_data['Name'].str.contains(caloriemeter_cold_filter), 'Category'] = 'Calorie Meter Cold'
            filtered_data.loc[filtered_data['Name'].str.contains(water_filter), 'Category'] = 'Water'
            filtered_data.loc[~filtered_data['Name'].str.contains(f"{electric_filter}|{gas_filter}|{caloriemeter_hot_filter}|{caloriemeter_cold_filter}|{water_filter}"), 'Category'] = 'Uncategorized'


            # Populate the table with filtered data
            for index, row in filtered_data.iterrows():
                tree.insert("", "end", values=row.tolist())

        # Adjust the column widths
            sayac_table.column("Id", width=50, anchor="center")
            sayac_table.column("Name", width=150, anchor="center")
            sayac_table.column("Description", width=200, anchor="center")
            sayac_table.column("Category", width=120, anchor="center")
            sayac_table.column("Assignment", width=100, anchor="center")

    def fetch_assignment_api_data():
        # Function for fetching data
        sayac_api_populate_table(sayac_table)

    def update_assignment_selected_rows():
        selected_items = sayac_table.selection()
        for item in selected_items:
            # Get the current values of the item
            current_values = sayac_table.item(item)['values']
            # Ensure the values list has enough elements
            if len(current_values) < 5:
                current_values += [''] * (5 - len(current_values))
            # Update the value in the Assignment column (index 4)
            current_values[4] = assignment_entry.get()
            # Update the values of the item
            sayac_table.item(item, values=current_values)

    def update_assignment_main_counter():
        selected_items = sayac_table.selection()
        for item in selected_items:
            # Get the current values of the item
            current_values = sayac_table.item(item)['values']
            # Ensure the values list has enough elements
            if len(current_values) < 5:
                current_values += [''] * (5 - len(current_values))
            # Update the value in the Assignment column (index 4)
            current_values[4] = "Main Counter"
            # Update the values of the item
            sayac_table.item(item, values=current_values)

    def update_assignment_common_counter():
        selected_items = sayac_table.selection()
        for item in selected_items:
            # Get the current values of the item
            current_values = sayac_table.item(item)['values']
            # Ensure the values list has enough elements
            if len(current_values) < 5:
                current_values += [''] * (5 - len(current_values))
            # Update the value in the Assignment column (index 4)
            current_values[4] = "Common Counter"
            # Update the values of the item
            sayac_table.item(item, values=current_values)

    def assignment_post_to_sql():
        assignmentdf = pd.DataFrame(columns=["Id", "Name", "Description", "Category", "Assignment"])

        # Iterate over the items in the table
        for item in sayac_table.get_children():
            values = sayac_table.item(item)["values"]
            # Ensure the values list has enough elements
            if len(values) < 5:
                values += [''] * (5 - len(values))
            # Append the values to the DataFrame
            assignmentdf = assignmentdf.append(pd.Series(values, index=assignmentdf.columns), ignore_index=True)

        try:
            # Insert the DataFrame into the SQL table
            assignmentdf.to_sql('sayac_assignment', con=engine, if_exists='replace', index=False)

            # Show a success message box
            messagebox.showinfo("Post Data to SQL Server", "Data posted into SQL table successfully!")
        except Exception as e:
            # Show an error message box
            messagebox.showerror("Error", f"Failed to post data to SQL table: {str(e)}")

    def assignment_get_from_sql():
        # Query the SQL server to fetch the data
        query = "SELECT Id, Name, Description, Category, Assignment FROM sayac_assignment"
        assignmentdf = pd.read_sql(query, con=engine)

        # Clear existing table data
        sayac_table.delete(*sayac_table.get_children())

        # Populate the table with the retrieved data
        for index, row in assignmentdf.iterrows():
            values = [row['Id'], row['Name'], row['Description'], row['Category'], row['Assignment']]
            sayac_table.insert("", "end", values=values)

    def factors_from_sql(engine,session):
           # Create a session object
        session = session()

        # Fetch the data from the SQL table
        table_name = "invoice_factor"
        column_names = ["category", "label", "value"]
        query = text(f"SELECT {', '.join(column_names)} FROM {table_name}")
        result = session.execute(query)

        # Create a dictionary to hold the label-value pairs
        invoice_factor_data = {"category": [], "label": [], "value": []}


        # Populate the dictionary with the retrieved data
        for row in result:
            invoice_factor_data["category"].append(row.category)
            invoice_factor_data["label"].append(row.label)
            invoice_factor_data["value"].append(row.value)

        #value assignment

        # Heating factors assignment
        heating_category_labels = [
            "Water_df1",
            "Water_df2",
            "Water_kf1",
            "Water_kf2",
            "Water_kf3",
            "Water_kf4",
            "Water_kf5"
        ]

        heating_name_boxes = [
            name_box_df_W1,
            name_box_df_W2,
            name_box_kf_W1,
            name_box_kf_W2,
            name_box_kf_W3,
            name_box_kf_W4,
            name_box_kf_W5
        ]

        heating_value_boxes = [
            value_box_df_W1,
            value_box_df_W2,
            value_box_kf_W1,
            value_box_kf_W2,
            value_box_kf_W3,
            value_box_kf_W4,
            value_box_kf_W5
        ]

        for category, name_box, value_box in zip(heating_category_labels, heating_name_boxes, heating_value_boxes):
            # Find the index of the matching category
            index = invoice_factor_data['category'].index(category)

            # Retrieve the label and value using the index
            label = invoice_factor_data['label'][index]
            value = invoice_factor_data['value'][index]

            # Insert the label and value into the respective entry boxes
            name_box.delete(0, tk.END)
            name_box.insert(tk.END, label)
            value_box.delete(0, tk.END)
            value_box.insert(tk.END, value)


        # Electric factors assignment
        electric_category_labels = [
            "Electric_df1",
            "Electric_df2",
            "Electric_kf1",
            "Electric_kf2",
            "Electric_kf3",
            "Electric_kf4",
            "Electric_kf5"
        ]

        electric_name_boxes = [
            name_box_df_E1,
            name_box_df_E2,
            name_box_kf_E1,
            name_box_kf_E2,
            name_box_kf_E3,
            name_box_kf_E4,
            name_box_kf_E5
        ]

        electric_value_boxes = [
            value_box_df_E1,
            value_box_df_E2,
            value_box_kf_E1,
            value_box_kf_E2,
            value_box_kf_E3,
            value_box_kf_E4,
            value_box_kf_E5
        ]

        for category, name_box, value_box in zip(electric_category_labels, electric_name_boxes, electric_value_boxes):
            # Find the index of the matching category
            index = invoice_factor_data['category'].index(category)

            # Retrieve the label and value using the index
            label = invoice_factor_data['label'][index]
            value = invoice_factor_data['value'][index]

            # Insert the label and value into the respective entry boxes
            name_box.delete(0, tk.END)
            name_box.insert(tk.END, label)
            value_box.delete(0, tk.END)
            value_box.insert(tk.END, value)





        # Gas factors assignment
        gas_category_labels = [
            "Gas_df1",
            "Gas_df2",
            "Gas_kf1",
            "Gas_kf2",
            "Gas_kf3",
            "Gas_kf4",
            "Gas_kf5"
        ]

        gas_name_boxes = [
            name_box_df_G1,
            name_box_df_G2,
            name_box_kf_G1,
            name_box_kf_G2,
            name_box_kf_G3,
            name_box_kf_G4,
            name_box_kf_G5
        ]

        gas_value_boxes = [
            value_box_df_G1,
            value_box_df_G2,
            value_box_kf_G1,
            value_box_kf_G2,
            value_box_kf_G3,
            value_box_kf_G4,
            value_box_kf_G5
        ]

        for category, name_box, value_box in zip(gas_category_labels, gas_name_boxes, gas_value_boxes):
            # Find the index of the matching category
            index = invoice_factor_data['category'].index(category)

            # Retrieve the label and value using the index
            label = invoice_factor_data['label'][index]
            value = invoice_factor_data['value'][index]

            # Insert the label and value into the respective entry boxes
            name_box.delete(0, tk.END)
            name_box.insert(tk.END, label)
            value_box.delete(0, tk.END)
            value_box.insert(tk.END, value)




        # Caloriemeter Hot factors assignment
        calorie_meter_hot_category_labels = [
            "Calorie_Meter_Hot_df1",
            "Calorie_Meter_Hot_df2",
            "Calorie_Meter_Hot_kf1",
            "Calorie_Meter_Hot_kf2",
            "Calorie_Meter_Hot_kf3",
            "Calorie_Meter_Hot_kf4",
            "Calorie_Meter_Hot_kf5"
        ]

        calorie_meter_hot_name_boxes = [
            name_box_df_CH1,
            name_box_df_CH2,
            name_box_kf_CH1,
            name_box_kf_CH2,
            name_box_kf_CH3,
            name_box_kf_CH4,
            name_box_kf_CH5
        ]

        calorie_meter_hot_value_boxes = [
            value_box_df_CH1,
            value_box_df_CH2,
            value_box_kf_CH1,
            value_box_kf_CH2,
            value_box_kf_CH3,
            value_box_kf_CH4,
            value_box_kf_CH5
        ]

        for category, name_box, value_box in zip(calorie_meter_hot_category_labels, calorie_meter_hot_name_boxes, calorie_meter_hot_value_boxes):
            # Find the index of the matching category
            index = invoice_factor_data['category'].index(category)

            # Retrieve the label and value using the index
            label = invoice_factor_data['label'][index]
            value = invoice_factor_data['value'][index]

            # Insert the label and value into the respective entry boxes
            name_box.delete(0, tk.END)
            name_box.insert(tk.END, label)
            value_box.delete(0, tk.END)
            value_box.insert(tk.END, value)




        # Caloriemeter Cold factors assignment
        calorie_meter_cold_category_labels = [
            "Calorie_Meter_Cold_df1",
            "Calorie_Meter_Cold_df2",
            "Calorie_Meter_Cold_kf1",
            "Calorie_Meter_Cold_kf2",
            "Calorie_Meter_Cold_kf3",
            "Calorie_Meter_Cold_kf4",
            "Calorie_Meter_Cold_kf5"
        ]

        calorie_meter_cold_name_boxes = [
            name_box_df_CC1,
            name_box_df_CC2,
            name_box_kf_CC1,
            name_box_kf_CC2,
            name_box_kf_CC3,
            name_box_kf_CC4,
            name_box_kf_CC5
        ]

        calorie_meter_cold_value_boxes = [
            value_box_df_CC1,
            value_box_df_CC2,
            value_box_kf_CC1,
            value_box_kf_CC2,
            value_box_kf_CC3,
            value_box_kf_CC4,
            value_box_kf_CC5
        ]

        for category, name_box, value_box in zip(calorie_meter_cold_category_labels, calorie_meter_cold_name_boxes, calorie_meter_cold_value_boxes):
            # Find the index of the matching category
            index = invoice_factor_data['category'].index(category)

            # Retrieve the label and value using the index
            label = invoice_factor_data['label'][index]
            value = invoice_factor_data['value'][index]

            # Insert the label and value into the respective entry boxes
            name_box.delete(0, tk.END)
            name_box.insert(tk.END, label)
            value_box.delete(0, tk.END)
            value_box.insert(tk.END, value)





        # Close the session
        session.close()

    def factors_to_sql(engine, session):
         
        # Create a session object
        session = session()

        water_result = session.execute(text("SELECT value FROM invoice_factor WHERE category = 'Water_df1'")).fetchone()
        electric_result = session.execute(text("SELECT value FROM invoice_factor WHERE category = 'Electric_df1'")).fetchone()
        gas_result = session.execute(text("SELECT value FROM invoice_factor WHERE category = 'Gas_df1'")).fetchone()
        calorie_meter_hot_result = session.execute(text("SELECT value FROM invoice_factor WHERE category = 'Calorie_Meter_Hot_df1'")).fetchone()
        calorie_meter_cold_result = session.execute(text("SELECT value FROM invoice_factor WHERE category = 'Calorie_Meter_Cold_df1'")).fetchone()
    
        # Store the value in a variable
        if water_result:
            df_W1 = water_result[0]

        if electric_result:
            df_E1 = electric_result[0]

        if gas_result:
            df_G1 = gas_result[0]

        if calorie_meter_hot_result:
            df_CH1 = calorie_meter_hot_result[0]

        if calorie_meter_cold_result:
            df_CC1 = calorie_meter_cold_result[0]

        
        # Close the session
        session.close()

        
        #gives default values

        #WATER
        if value_box_df_W2.get() == "":
            df_W2 = 1
        else:
            df_W2 = value_box_df_W2.get()

        if value_box_kf_W1.get() == "":
            kf_W1 = 0
        else:
            kf_W1 = value_box_kf_W1.get()
        if value_box_kf_W2.get() == "":
            kf_W2 = 0
        else:
            kf_W2 = value_box_kf_W2.get()
        if value_box_kf_W3.get() == "":
            kf_W3 = 0
        else:
            kf_W3 = value_box_kf_W3.get()
        if value_box_kf_W4.get() == "":
            kf_W4 = 0
        else:
            kf_W4 = value_box_kf_W4.get()
        if value_box_kf_W5.get() == "":
            kf_W5 = 0
        else:
            kf_W5 = value_box_kf_W5.get()



         #ELECTRIC
        if value_box_df_E2.get() == "":
            df_E2 = 1
        else:
            df_E2 = value_box_df_E2.get()

        if value_box_kf_E1.get() == "":
            kf_E1 = 0
        else:
            kf_E1 = value_box_kf_E1.get()
        if value_box_kf_E2.get() == "":
            kf_E2 = 0
        else:
            kf_E2 = value_box_kf_E2.get()
        if value_box_kf_E3.get() == "":
            kf_E3 = 0
        else:
            kf_E3 = value_box_kf_E3.get()
        if value_box_kf_E4.get() == "":
            kf_E4 = 0
        else:
            kf_E4 = value_box_kf_E4.get()
        if value_box_kf_E5.get() == "":
            kf_E5 = 0
        else:
            kf_E5 = value_box_kf_E5.get()


        
                 #GAS
        if value_box_df_G2.get() == "":
            df_G2 = 1
        else:
            df_G2 = value_box_df_G2.get()

        if value_box_kf_G1.get() == "":
            kf_G1 = 0
        else:
            kf_G1 = value_box_kf_G1.get()
        if value_box_kf_G2.get() == "":
            kf_G2 = 0
        else:
            kf_G2 = value_box_kf_G2.get()
        if value_box_kf_G3.get() == "":
            kf_G3 = 0
        else:
            kf_G3 = value_box_kf_G3.get()
        if value_box_kf_G4.get() == "":
            kf_G4 = 0
        else:
            kf_G4 = value_box_kf_G4.get()
        if value_box_kf_G5.get() == "":
            kf_G5 = 0
        else:
            kf_G5 = value_box_kf_G5.get()



                 #CALORIEMETER HOT
        if value_box_df_CH2.get() == "":
            df_CH2 = 1
        else:
            df_CH2 = value_box_df_CH2.get()

        if value_box_kf_CH1.get() == "":
            kf_CH1 = 0
        else:
            kf_CH1 = value_box_kf_CH1.get()
        if value_box_kf_CH2.get() == "":
            kf_CH2 = 0
        else:
            kf_CH2 = value_box_kf_CH2.get()
        if value_box_kf_CH3.get() == "":
            kf_CH3 = 0
        else:
            kf_CH3 = value_box_kf_CH3.get()
        if value_box_kf_CH4.get() == "":
            kf_CH4 = 0
        else:
            kf_CH4 = value_box_kf_CH4.get()
        if value_box_kf_CH5.get() == "":
            kf_CH5 = 0
        else:
            kf_CH5 = value_box_kf_CH5.get()




                         #CALORIEMETER COLD
        if value_box_df_CC2.get() == "":
            df_CC2 = 1
        else:
            df_CC2 = value_box_df_CC2.get()

        if value_box_kf_CC1.get() == "":
            kf_CC1 = 0
        else:
            kf_CC1 = value_box_kf_CC1.get()
        if value_box_kf_CC2.get() == "":
            kf_CC2 = 0
        else:
            kf_CC2 = value_box_kf_CC2.get()
        if value_box_kf_CC3.get() == "":
            kf_CC3 = 0
        else:
            kf_CC3 = value_box_kf_CC3.get()
        if value_box_kf_CC4.get() == "":
            kf_CC4 = 0
        else:
            kf_CC4 = value_box_kf_CC4.get()
        if value_box_kf_CC5.get() == "":
            kf_CC5 = 0
        else:
            kf_CC5 = value_box_kf_CC5.get()


        
        # Define the labels and corresponding text boxes
        labels_text_boxes = [
            ("Water_df1",name_box_df_W1, df_W1 ),
            ("Water_df2",name_box_df_W2, df_W2 ),
            ("Water_kf1",name_box_kf_W1, kf_W1 ),
            ("Water_kf2",name_box_kf_W2, kf_W2 ),
            ("Water_kf3",name_box_kf_W3, kf_W3 ),
            ("Water_kf4",name_box_kf_W4, kf_W4 ),
            ("Water_kf5",name_box_kf_W5, kf_W5 ),
            ("Electric_df1",name_box_df_E1, df_E1 ),
            ("Electric_df2",name_box_df_E2, df_E2 ),
            ("Electric_kf1",name_box_kf_E1, kf_E1 ),
            ("Electric_kf2",name_box_kf_E2, kf_E2 ),
            ("Electric_kf3",name_box_kf_E3, kf_E3 ),
            ("Electric_kf4",name_box_kf_E4, kf_E4 ),
            ("Electric_kf5",name_box_kf_E5, kf_E5 ),
            ("Gas_df1",name_box_df_G1, df_G1 ),
            ("Gas_df2",name_box_df_G2, df_G2 ),
            ("Gas_kf1",name_box_kf_G1, kf_G1 ),
            ("Gas_kf2",name_box_kf_G2, kf_G2 ),
            ("Gas_kf3",name_box_kf_G3, kf_G3 ),
            ("Gas_kf4",name_box_kf_G4, kf_G4 ),
            ("Gas_kf5",name_box_kf_G5, kf_G5 ),
            ("Calorie_Meter_Hot_df1",name_box_df_CH1, df_CH1 ),
            ("Calorie_Meter_Hot_df2",name_box_df_CH2, df_CH2 ),
            ("Calorie_Meter_Hot_kf1",name_box_kf_CH1, kf_CH1 ),
            ("Calorie_Meter_Hot_kf2",name_box_kf_CH2, kf_CH2 ),
            ("Calorie_Meter_Hot_kf3",name_box_kf_CH3, kf_CH3 ),
            ("Calorie_Meter_Hot_kf4",name_box_kf_CH4, kf_CH4 ),
            ("Calorie_Meter_Hot_kf5",name_box_kf_CH5, kf_CH5 ),
            ("Calorie_Meter_Cold_df1",name_box_df_CC1, df_CC1 ),
            ("Calorie_Meter_Cold_df2",name_box_df_CC2, df_CC2 ),
            ("Calorie_Meter_Cold_kf1",name_box_kf_CC1, kf_CC1 ),
            ("Calorie_Meter_Cold_kf2",name_box_kf_CC2, kf_CC2 ),
            ("Calorie_Meter_Cold_kf3",name_box_kf_CC3, kf_CC3 ),
            ("Calorie_Meter_Cold_kf4",name_box_kf_CC4, kf_CC4 ),
            ("Calorie_Meter_Cold_kf5",name_box_kf_CC5, kf_CC5 ),
            # Add more labels and text boxes as needed
        ]

        # Create a dictionary to hold the label-value pairs
        invoice_factor_data = {"category": [], "label": [], "value": []}

        # Retrieve values from the text boxes and populate the dictionary
        for category,text_box, value in labels_text_boxes:
            #value = text_box.get()
            label = text_box.get() 
            invoice_factor_data["category"].append(category)
            invoice_factor_data["label"].append(label)
            invoice_factor_data["value"].append(value)

        # Create a DataFrame from the dictionary
        invoice_factor_df = pd.DataFrame(invoice_factor_data)

        # Define the table name and column names
        table_name = "invoice_factor"
        column_names = ["Invoice Category","Invoice Factor Name", "Factor Value"]

        try:
            # Insert the DataFrame into the SQL table
            invoice_factor_df.to_sql(table_name, con=engine, if_exists="replace", index=False)

            # Show a success message box
            messagebox.showinfo('Success', 'Values stored in SQL table.')
        except Exception as e:
            # Show an error message box
            messagebox.showerror('Error', f'Failed to store values in SQL table: {str(e)}')

    def invoice_usage_to_sql(engine, session):

        #WATER
        if measurement_W.get() == "":
            water_invoice_usage = 0
        else:
            water_invoice_usage = measurement_W.get()

        if measurement_W2.get() == "":
            water_invoice_cost = 0
        else:
            water_invoice_cost = measurement_W2.get()


        #ELECTRIC
        if measurement_E.get() == "":
            electric_invoice_usage = 0
        else:
            electric_invoice_usage = measurement_E.get()

        if measurement_E2.get() == "":
            electric_invoice_cost = 0
        else:
            electric_invoice_cost = measurement_E2.get()


        #GAS
        if measurement_G.get() == "":
            gas_invoice_usage = 0
        else:
            gas_invoice_usage = measurement_G.get()

        if measurement_G2.get() == "":
            gas_invoice_cost = 0
        else:
            gas_invoice_cost = measurement_G2.get()

        
        #CALORIEMETER HOT
        if measurement_CH.get() == "":
            caloriemeter_hot_invoice_usage = 0
        else:
            caloriemeter_hot_invoice_usage = measurement_CH.get()

        if measurement_CH2.get() == "":
            caloriemeter_hot_invoice_cost = 0
        else:
            caloriemeter_hot_invoice_cost = measurement_CH2.get()


        #CALORIEMETER COLD
        if measurement_CC.get() == "":
            caloriemeter_cold_invoice_usage = 0
        else:
            caloriemeter_cold_invoice_usage = measurement_CC.get()

        if measurement_CC2.get() == "":
            caloriemeter_cold_invoice_cost = 0
        else:
            caloriemeter_cold_invoice_cost = measurement_CC2.get()
        

        # Define the labels and corresponding text boxes
        invoice_entered_values = [
            ("Water",water_invoice_usage, water_invoice_cost ),
            ("Electric",electric_invoice_usage, electric_invoice_cost ),
            ("Gas",gas_invoice_usage, gas_invoice_cost ),
            ("Calorie_Meter_Hot",caloriemeter_hot_invoice_usage, caloriemeter_hot_invoice_cost ),
            ("Calorie_Meter_Cold",caloriemeter_cold_invoice_usage, caloriemeter_cold_invoice_cost ),
            # Add more labels and text boxes as needed
        ]

        # Create a dictionary to hold the label-value pairs
        invoice_entered_dict = {"type": [], "type_usage": [], "type_cost": []}

        # Retrieve values from the text boxes and populate the dictionary
        for invoice_type,invoice_usage, invoice_cost in invoice_entered_values:
            invoice_entered_dict["type"].append(invoice_type)
            invoice_entered_dict["type_usage"].append(invoice_usage)
            invoice_entered_dict["type_cost"].append(invoice_cost)

        # Create a DataFrame from the dictionary
        invoice_entered_df = pd.DataFrame(invoice_entered_dict)

        # Define the table name and column names
        table_name = "invoice_entered"
        column_names = ["type","type_usage", "type_cost"]

        try:
            # Insert the DataFrame into the SQL table
            invoice_entered_df.to_sql(table_name, con=engine, if_exists="replace", index=False)

            # Show a success message box
            messagebox.showinfo('Success', 'Values stored in SQL table.')
        except Exception as e:
            # Show an error message box
            messagebox.showerror('Error', f'Failed to store values in SQL table: {str(e)}')
   
    def invoice_usage_from_sql(engine,session):

           # Create a session object
        session = session()

        # Fetch the data from the SQL table
        table_name = "invoice_entered"
        column_names = ["type", "type_usage", "type_cost"]
        query = text(f"SELECT {', '.join(column_names)} FROM {table_name}")
        result = session.execute(query)

        # Create a dictionary to hold the label-value pairs
        invoice_usage_fetch_dict = {"type": [], "type_usage": [], "type_cost": []}


        # Populate the dictionary with the retrieved data
        for row in result:
            invoice_usage_fetch_dict["type"].append(row.type)
            invoice_usage_fetch_dict["type_usage"].append(row.type_usage)
            invoice_usage_fetch_dict["type_cost"].append(row.type_cost)


        # Retrieve the data from the dictionary
        types = invoice_usage_fetch_dict["type"]
        usages = invoice_usage_fetch_dict["type_usage"]
        costs = invoice_usage_fetch_dict["type_cost"]


        # Insert the label and value into the respective entry boxes
        measurement_W.delete(0, tk.END)
        measurement_W.insert(tk.END, usages[0])

        measurement_W2.delete(0, tk.END)
        measurement_W2.insert(tk.END, costs[0])


        measurement_E.delete(0, tk.END)
        measurement_E.insert(tk.END, usages[1])

        measurement_E2.delete(0, tk.END)
        measurement_E2.insert(tk.END, costs[1])

    
        measurement_G.delete(0, tk.END)
        measurement_G.insert(tk.END, usages[2])

        measurement_G2.delete(0, tk.END)
        measurement_G2.insert(tk.END, costs[2])

        
        measurement_CH.delete(0, tk.END)
        measurement_CH.insert(tk.END, usages[3])

        measurement_CH2.delete(0, tk.END)
        measurement_CH2.insert(tk.END, costs[3])

        
        measurement_CC.delete(0, tk.END)
        measurement_CC.insert(tk.END, usages[4])

        measurement_CC2.delete(0, tk.END)
        measurement_CC2.insert(tk.END, costs[4])

        # Close the session
        session.close()

    def refresh_dropdown_assignment_data():
        current_assignment_df = pd.DataFrame(columns=["Id", "Name", "Description", "Category", "Assignment"])

        query = "SELECT Id, Name, Description, Category, Assignment FROM sayac_assignment"
        current_assignment_df = pd.read_sql(query, con=engine)

        unique_assignments = current_assignment_df['Assignment'].unique()

        # Remove "Main Counter" and "Common Counter" from the unique_assignments list
        unique_assignments = [assignment for assignment in unique_assignments if assignment not in ["Main Counter", "Common Counter"]]

        # Clear the existing values in the assignment_dropdown
        assignment_dropdown['values'] = ()

        # Set the updated unique_assignments as the values for the assignment_dropdown
        assignment_dropdown['values'] = unique_assignments

    def assignment_dropdown_selected(event):
        global selected_assignment
        selected_assignment = assignment_dropdown.get()

    def fatura_type_dropdown_selected(event):
        global fatura_type
        fatura_type = fatura_type_dropdown.get()

    def currency_dropdown_selected(event):
        global currency
        currency = currency_dropdown.get()

    def get_selected_start_date(start_text_widget):
        global start_date_input
        selected_date = cal.selection_get()
        start_text_widget.delete(1.0, tk.END)  # Clear previous content
        start_text_widget.insert(tk.END, str(selected_date))
        dialog.destroy()  # Close the dialog window
        start_date_input = start_text_widget.get(1.0, tk.END).strip()
        
    def get_selected_end_date(end_text_widget):
        global end_date_input
        selected_date = cal.selection_get()
        end_text_widget.delete(1.0, tk.END)  # Clear previous content
        end_text_widget.insert(tk.END, str(selected_date))
        dialog.destroy()  # Close the dialog window
        end_date_input = end_text_widget.get(1.0, tk.END).strip()

    def open_start_date_picker(start_text_widget):
        global dialog, cal
        dialog = tk.Toplevel(mainwindow)
        dialog.title("Select Start Date")
        cal = Calendar(dialog, selectmode="day")
        cal.pack(padx=10, pady=10)
        button = tk.Button(dialog, text="Select Start Date", command=lambda: get_selected_start_date(start_text_widget))
        button.pack(pady=5)

    def open_end_date_picker(end_text_widget):
        global dialog, cal
        dialog = tk.Toplevel(mainwindow)
        dialog.title("Select End Date")
        cal = Calendar(dialog, selectmode="day")
        cal.pack(padx=10, pady=10)
        button = tk.Button(dialog, text="Select End Date", command=lambda: get_selected_end_date(end_text_widget))
        button.pack(pady=5)

    def customer_data_prep(engine, session):
        global result_df  # Declare agg_data_df as a global variable
        
        # Extract the year, month, and day using string manipulation
        start_year = int(start_date_input[:4])
        start_month = int(start_date_input[5:7])
        start_day = int(start_date_input[8:])

        end_year = int(end_date_input[:4])
        end_month = int(end_date_input[5:7])
        end_day = int(end_date_input[8:])

        start_time = datetime(start_year, start_month, start_day, 00, 00,00)
        finish_time = datetime(end_year, end_month, end_day, 23, 59, 59)

        #start 1 feb 2023
        #638108064000000000

        #convert start time to ticks
        t1 = datetime(1, 1, 1)
        seconds3 = (start_time - t1).total_seconds()
        ticks3 = seconds3 * 10**7
        starttimeticks = Decimal(ticks3)

        #convert finish time to ticks
        seconds4 = (finish_time - t1).total_seconds()
        ticks4 = seconds4 * 10**7
        finishtimeticks = Decimal(ticks4)
        
        print("fatura type")
        print(fatura_type)

        customer_data_query = "SELECT Id, Name, Description, Category, Assignment FROM sayac_assignment"
        customer_data_sqldf = pd.read_sql(customer_data_query, con=engine)
        print("full list")
        print(customer_data_sqldf)
        customer_data_sqldf = customer_data_sqldf[customer_data_sqldf['Category'] == fatura_type]
 

        print("filtered list")
        print(customer_data_sqldf)

        # Check if customer_data_sqldf is empty (has no rows)
        if customer_data_sqldf.empty:
            messagebox.showinfo("Empty Selection", "The selection you made does not have any data.")
            return  # Exit the function if it's empty

        #filter out ortak ve ana sayaclar
        all_data_sqldf = customer_data_sqldf[customer_data_sqldf['Assignment'] != "Common Counter"]
        all_data_sqldf = customer_data_sqldf[customer_data_sqldf['Assignment'] != "Main Counter"]
        all_data_id_list = all_data_sqldf['Id'].tolist()
        customer_data_sqldf = customer_data_sqldf.loc[customer_data_sqldf['Assignment'] == selected_assignment]
        customer_data_id_list = customer_data_sqldf['Id'].tolist()
        customer_data_df = pd.DataFrame()


        with requests.Session() as s:
            loginresponse = s.post(apiurl, data=apipayload)
            for object in customer_data_id_list:
                #get AGGREGATED HISTORICAL DATA here inside the session
                r = s.get(api_command_url+"AggregatedData?options.objectId="+str(object)+"&options.dateFrom="+str(starttimeticks)+"&options.dateTo="+str(finishtimeticks)+"&options.pageNumber=1&options.itemsPerPage=10000&options.aggregationType=AVG&options.aggregationLevel=Day")
                text_data = r.text
                json_data = json.loads(text_data)
                mydata = json_data["AggregatedDataValues"]
                customer_data_newdf = pd.DataFrame(mydata)
                customer_data_df=pd.concat([customer_data_df,customer_data_newdf])
            customer_data_df=customer_data_df.rename(columns = {'AggregatedValue':'AggregatedValue-AVG'})
            #df1 = df1.stack().str.replace(',','.').unstack()

            #rework the columns
            customer_data_df.drop('AggregationFunctionName', axis=1, inplace=True)
            customer_data_df.drop('AggregationTypeName', axis=1, inplace=True)
            customer_data_df.drop('NrOccurrences', axis=1, inplace=True)
            customer_data_df.drop('IsComplete', axis=1, inplace=True)
            customer_data_df.drop('Id', axis=1, inplace=True)
            customer_data_df.drop('AggregationLevelName', axis=1, inplace=True)
            customer_data_df=customer_data_df.rename(columns = {'DataObjectID':'Id'})
            customer_data_df=customer_data_df.rename(columns = {'CalculationTimestamp':'Date'})
            customer_data_df = customer_data_df[['Id', 'Date', 'AggregatedValue-AVG']]
            customer_data_df = customer_data_df.reset_index(drop=True)  # Drop the index
            customer_data_agg_data_df = customer_data_df
            customer_data_agg_data_df["AggregatedValue-AVG"] = customer_data_agg_data_df["AggregatedValue-AVG"].round(0)

        # Convert the customer_data_id_list to a DataFrame
        #customer_data_id_df = pd.DataFrame(customer_data_id_list)
        print("fatura type")
        print(fatura_type)

        print("customer_data_id_list")
        print(customer_data_id_list)
       
        print("df before anything")
        print(customer_data_agg_data_df)
        #df for aggregated data
        customer_data_agg_data_df = customer_data_df.copy()

        #if any value is less than zero, delete that row
        mask = (customer_data_agg_data_df['AggregatedValue-AVG'] < 0)
        customer_data_agg_data_df = customer_data_agg_data_df[~mask]
     
        customer_data_agg_data_df = customer_data_agg_data_df.rename(columns={'AggregatedValue-AVG': 'Customer Usage'})

        # Extract the value from the column "ColumnName" for the first row
        global first_reading_date
        global last_reading_date


        global electric_first_reading
        global electric_last_reading
        global gas_first_reading
        global gas_last_reading
        global water_first_reading
        global water_last_reading
        global caloriemeter_hot_first_reading
        global caloriemeter_hot_last_reading
        global caloriemeter_cold_first_reading
        global caloriemeter_cold_last_reading


        print("df before anything just rename column")
        print(customer_data_agg_data_df)

    
        # Sort the DataFrame by 'ID' and 'Date'
        df_sorted = customer_data_agg_data_df.sort_values(by=['Date'])
        print("df sorted")
        print(df_sorted)
        
        # Group the sorted DataFrame by 'ID'
        grouped = df_sorted.groupby('Id')
        print("df grouped")
       
        # Create an empty list to store individual DataFrames
        dfs = []

        # Create an empty DataFrame with column names
        result_df = pd.DataFrame(columns=['Id', 'FirstReadingDate', 'LastReadingDate', 'ReadingDifference'])

        # Iterate through each group
        for group_id, group_df in grouped:
            # Get the first and last readings for each group
            first_reading = group_df.iloc[0]['Customer Usage']
            last_reading = group_df.iloc[-1]['Customer Usage']
            first_reading_date = group_df.iloc[0]['Date']
            last_reading_date = group_df.iloc[-1]['Date']
            
            # Calculate the reading difference
            reading_difference = last_reading - first_reading
            
            # Create a DataFrame with the results for this group
            result_df = pd.DataFrame({'Id': [group_id], 'FirstReadingDate': [first_reading_date], 'LastReadingDate': [last_reading_date], 'ReadingDifference': [reading_difference]})
    
            # Append this DataFrame to the list of individual DataFrames
            dfs.append(result_df)

        # Concatenate the individual DataFrames into the final result DataFrame
        result_df = pd.concat(dfs, ignore_index=True)
        
        print("results df")
        print(result_df)




        #ALL DATA OLCUM SIMDI


        #get the total
        all_data_df1 = pd.DataFrame()


        with requests.Session() as s:
            loginresponse = s.post(apiurl, data=apipayload)
            for object in all_data_id_list:
                r = s.get(api_command_url+"AggregatedData?options.objectId="+str(object)+"&options.dateFrom="+str(starttimeticks)+"&options.dateTo="+str(finishtimeticks)+"&options.pageNumber=1&options.itemsPerPage=10000&options.aggregationType=AVG&options.aggregationLevel=Day")
                text_data = r.text
                json_data = json.loads(text_data)
                mydata = json_data["AggregatedDataValues"]
                all_data_newdf = pd.DataFrame(mydata)
                all_data_df1=pd.concat([all_data_df1,all_data_newdf])
            all_data_df1=all_data_df1.rename(columns = {'AggregatedValue':'AggregatedValue-AVG'})


            #rework the columns
            all_data_df1.drop('AggregationFunctionName', axis=1, inplace=True)
            all_data_df1.drop('AggregationTypeName', axis=1, inplace=True)
            all_data_df1.drop('NrOccurrences', axis=1, inplace=True)
            all_data_df1.drop('IsComplete', axis=1, inplace=True)
            all_data_df1.drop('Id', axis=1, inplace=True)
            all_data_df1.drop('AggregationLevelName', axis=1, inplace=True)
            all_data_df1=all_data_df1.rename(columns = {'DataObjectID':'Id'})
            all_data_df1=all_data_df1.rename(columns = {'CalculationTimestamp':'Date'})
            all_data_df1 = all_data_df1[['Id', 'Date', 'AggregatedValue-AVG']]
            all_data_df1 = all_data_df1.merge(all_data_sqldf,left_on='Id', right_on='Id')[['Id','Name','Description','Category','Assignment','Date','AggregatedValue-AVG']]
            all_data_df1 = all_data_df1.reset_index(drop=True)  # Drop the index
            all_data_df1["AggregatedValue-AVG"] = all_data_df1["AggregatedValue-AVG"].round(0)      
 
        print("all_data_id_list")
        print(all_data_id_list)
        
        print("df before anything")
        print(all_data_df1)
        #df for aggregated data
        all_customers_sum_df = all_data_df1.copy()

        #if any value is less than zero, delete that row
        mask = (all_customers_sum_df['AggregatedValue-AVG'] < 0)
        all_customers_sum_df = all_customers_sum_df[~mask]
        all_customers_sum_df = all_customers_sum_df.rename(columns={'AggregatedValue-AVG': 'Customer Usage'})

     
        print("DataFrame Size:", all_customers_sum_df.shape)

    
        # Sort the DataFrame by 'ID' and 'Date'
        all_data_df_sorted = all_customers_sum_df.sort_values(by=['Date'])
        print("all data df sorted")
        print(all_data_df_sorted)
        
        # Group the sorted DataFrame by 'ID'
        all_data_grouped = all_data_df_sorted.groupby('Id')
        print("all data df grouped")
       
      # Create an empty list to store individual DataFrames
        all_data_dfs = []

        # Create a variable to store the grand total of reading differences
        grand_total_reading_difference = 0

        # Iterate through each group
        for all_data_group_id, all_data_group_df in all_data_grouped:
            # Get the first and last readings for each group
            all_data_first_reading = all_data_group_df.iloc[0]['Customer Usage']
            all_data_last_reading = all_data_group_df.iloc[-1]['Customer Usage']
            all_data_first_reading_date = all_data_group_df.iloc[0]['Date']
            all_data_last_reading_date = all_data_group_df.iloc[-1]['Date']

            # Calculate the reading difference
            all_data_reading_difference = all_data_last_reading - all_data_first_reading

            # Add the reading difference to the grand total
            grand_total_reading_difference += all_data_reading_difference

            # Create a DataFrame with the results for this group
            all_data_result_df = pd.DataFrame({
                'Id': [all_data_group_id],
                'FirstReadingDate': [all_data_first_reading_date],
                'LastReadingDate': [all_data_last_reading_date],
                'ReadingDifference': [all_data_reading_difference]
            })

            # Append this DataFrame to the list of individual DataFrames
            all_data_dfs.append(all_data_result_df)

        # Concatenate the individual DataFrames into the final result DataFrame
        all_data_result_df = pd.concat(all_data_dfs, ignore_index=True)

        # Print the grand total of reading differences
        print("Grand Total Reading Difference:", grand_total_reading_difference)

        print("all_data_result_df")
        print(all_data_result_df)
        


        #merih olcumler
        global musteriolcum
        global all_musteriler_olcum
        global ilk_olcum_gunu
        global son_olcum_gunu

        all_musteriler_olcum = grand_total_reading_difference
        musteriolcum=reading_difference
        ilk_olcum_gunu=first_reading_date
        son_olcum_gunu=last_reading_date

        print("all_musteriler_olcum")
        print(all_musteriler_olcum)
        print("musteriolcum")
        print(musteriolcum)
        print("ilk_olcum_gunu")
        print(ilk_olcum_gunu)
        print("son_olcum_gunu")
        print(son_olcum_gunu)






        # Create a session object
        session = session()
        # Fetch the data from the SQL table
        table_name = "invoice_entered"
        column_names = ["type", "type_usage", "type_cost"]
        query = text(f"SELECT {', '.join(column_names)} FROM {table_name}")
        result = session.execute(query)
        # Create a dictionary to hold the label-value pairs
        invoice_usage_fetch_dict = {"type": [], "type_usage": [], "type_cost": []}
        # Populate the dictionary with the retrieved data
        for row in result:
            invoice_usage_fetch_dict["type"].append(row.type)
            invoice_usage_fetch_dict["type_usage"].append(row.type_usage)
            invoice_usage_fetch_dict["type_cost"].append(row.type_cost)
        # Retrieve the data from the dictionary
        types = invoice_usage_fetch_dict["type"]
        usages = invoice_usage_fetch_dict["type_usage"]
        costs = invoice_usage_fetch_dict["type_cost"]

        water_usage = int(usages[0]) if usages[0] is not None else 0
        water_cost = (costs[0]) if costs[0] is not None else 0
        electric_usage = int(usages[1]) if usages[1] is not None else 0
        electric_cost = (costs[1]) if costs[1] is not None else 0
        gas_usage = int(usages[2]) if usages[2] is not None else 0
        gas_cost = (costs[2]) if costs[2] is not None else 0
        caloriemeter_hot_usage = int(usages[3]) if usages[3] is not None else 0
        caloriemeter_hot_cost = (costs[3]) if costs[3] is not None else 0
        caloriemeter_cold_usage = int(usages[4]) if usages[4] is not None else 0
        caloriemeter_cold_cost = (costs[4]) if costs[4] is not None else 0


        global water_df
        global electric_df
        global gas_df
        global caloriemeter_hot_df
        global caloriemeter_cold_df
        


        #calculate the dfs
        if water_usage == 0:
            water_usage = 1
        if electric_usage == 0:
            electric_usage = 1
        if gas_usage == 0:
            gas_usage = 1
        if caloriemeter_hot_usage == 0:
            caloriemeter_hot_usage = 1
        if caloriemeter_cold_usage == 0:
            caloriemeter_cold_usage = 1


        if water_cost == 0:
            water_cost = 1
        if electric_cost == 0:
            electric_cost = 1
        if gas_cost == 0:
            gas_cost = 1
        if caloriemeter_hot_cost == 0:
            caloriemeter_hot_cost = 1
        if caloriemeter_cold_cost == 0:
            caloriemeter_cold_cost = 1

        global value_df3


        if fatura_type == "Water":
            water_df = (water_usage/all_musteriler_olcum)
            water_df = water_df.round(2)
            value_df3 = water_cost
        elif fatura_type == "Electric":
            electric_df = (electric_usage/all_musteriler_olcum )
            electric_df = electric_df.round(2)
            value_df3 = electric_cost
        elif fatura_type == "Gas":
            gas_df = (gas_usage/all_musteriler_olcum)
            gas_df = gas_df.round(2)
            value_df3 = gas_cost
        elif fatura_type == "Caloriemeter Hot":
            caloriemeter_hot_df = (caloriemeter_hot_usage/all_musteriler_olcum)
            caloriemeter_hot_df = caloriemeter_hot_df.round(2)
            value_df3 = caloriemeter_hot_cost
        elif fatura_type == "Caloriemeter Cold":
            caloriemeter_cold_df = (caloriemeter_cold_usage/all_musteriler_olcum)
            caloriemeter_cold_df = caloriemeter_cold_df.round(2)
            value_df3 = caloriemeter_cold_cost
        else:
            # Handle the case where fatura_type doesn't match any of the specified options
            print("Invalid fatura_type")


        global musteri_adjusted
        if fatura_type == "Water":
            musteri_adjusted = (musteriolcum * (water_df)).round(2)
        elif fatura_type == "Electric":
            musteri_adjusted = (musteriolcum * (electric_df)).round(2)
        elif fatura_type == "Gas":
            musteri_adjusted = (musteriolcum * (gas_df)).round(2)
        elif fatura_type == "Caloriemeter Hot":
            musteri_adjusted = (musteriolcum * (caloriemeter_hot_df)).round(2)
        elif fatura_type == "Caloriemeter Cold":
            musteri_adjusted = (musteriolcum * (caloriemeter_cold_df)).round(2)
        
    

        print("fatura_type")
        print(fatura_type)
        print("electric_usage")
        print(electric_usage)
        print("electric_df")
        print(electric_df)
        
        print("musteri_adjusted")
        print(musteri_adjusted)

        # Execute the UPDATE statement
        try:
            # Execute the UPDATE statement
            with engine.connect() as connection:
                
                #write df1 to sql
                if fatura_type == "Water":
                    update_query_water =  text(
                        f"""
                        UPDATE invoice_factor
                        SET value = '{water_df}',
                            label = 'Water DF1 Calculated'
                        WHERE category = 'Water_df1';
                    """
                    )
                    connection.execute(update_query_water)
                if fatura_type == "Electric":
                    update_query_electric = text(
                        f"""
                        UPDATE invoice_factor
                        SET value = '{electric_df}',
                            label = 'Electric DF1 Calculated'
                        WHERE category = 'Electric_df1'
                        """
                    )
                    connection.execute(update_query_electric)

                if fatura_type == "Gas":
                    update_query_gas =  text(
                        f"""
                        UPDATE invoice_factor
                        SET value = '{gas_df}',
                            label = 'Gas DF1 Calculated'
                        WHERE category = 'Gas_df1';
                    """
                    )
                    connection.execute(update_query_gas)

                if fatura_type == "Caloriemeter Hot":
                    update_query_caloriemeter_hot =  text(
                        f"""
                        UPDATE invoice_factor
                        SET value = '{caloriemeter_hot_df}',
                            label = 'Calorie Meter Hot DF1 Calculated'
                        WHERE category = 'Calorie_Meter_Hot_df1';
                    """
                    )
                    connection.execute(update_query_caloriemeter_hot)

                if fatura_type == "Caloriemeter Cold":
                    update_query_caloriemeter_cold = text( 
                        f"""
                        UPDATE invoice_factor
                        SET value = '{caloriemeter_cold_df}',
                            label = 'Calorie Meter Cold DF1 Calculated'
                        WHERE category = 'Calorie_Meter_Cold_df1';
                    """
                    )
                    connection.execute(update_query_caloriemeter_cold)
                connection.commit()
                messagebox.showinfo("Invoice Factor Calculated", "Calculated Invoice Factor has been updated in SQL!")
        except SQLAlchemyError as e:
            print("SQLAlchemy Error:", str(e))
            messagebox.showwarning("Connection Error", "An error occurred while updating the data. Please check your connection to the server.")





        # Query the SQL server to fetch the data
        query = "SELECT category, label, value FROM invoice_factor"
        invoice_factor_df = pd.read_sql(query, con=engine)


        print("invoice_factor_df")
        print(invoice_factor_df)


        print("before anything result_df")
        print(result_df)

        result_df['Category'] = fatura_type
        result_df['Customer'] = selected_assignment
        result_df['Calculated Total Reading'] = all_musteriler_olcum
        result_df['Adjusted Reading'] = musteri_adjusted

        if fatura_type == "Water":
            result_df['Invoice Total Usage'] = water_usage
            result_df['DF1'] = water_df
        if fatura_type == "Electric":
            result_df['Invoice Total Usage'] = electric_usage
            result_df['DF1'] = electric_df
        if fatura_type == "Gas":
            result_df['Invoice Total Usage'] = gas_usage
            result_df['DF1'] = gas_df
        if fatura_type == "Caloriemeter Hot":
            result_df['Invoice Total Usage'] = caloriemeter_hot_usage
            result_df['DF1'] = caloriemeter_hot_df
        if fatura_type == "Caloriemeter Cold":
            result_df['Invoice Total Usage'] = caloriemeter_cold_usage
            result_df['DF1'] = caloriemeter_cold_df

        #rename
        result_df = result_df.rename(columns={'Id': 'Counter ID'})
        result_df = result_df.rename(columns={'FirstReadingDate': 'First Reading Date'})
        result_df = result_df.rename(columns={'LastReadingDate': 'Last Reading Date'})
        result_df = result_df.rename(columns={'ReadingDifference': 'Reading'})

        print("before kfs result_df")
        print(result_df)

        # Create the category name based on fatura_type
        df2_category_to_search = fatura_type + "_df2"
        kf1_category_to_search = fatura_type + "_kf1"
        kf2_category_to_search = fatura_type + "_kf2"
        kf3_category_to_search = fatura_type + "_kf3"
        kf4_category_to_search = fatura_type + "_kf4"
        kf5_category_to_search = fatura_type + "_kf5"

        global value_df2
        value_df2 = invoice_factor_df.loc[invoice_factor_df['category'] == df2_category_to_search, 'value'].values[0]
        result_df["DF2 Result"] = ((musteri_adjusted * float(value_df2))).round(2)
        df2_musteri_adjusted =result_df["DF2 Result"]

        
        global df3_result
        df3_result= df2_musteri_adjusted * float(value_df3)

        value_kf1 = invoice_factor_df.loc[invoice_factor_df['category'] == kf1_category_to_search, 'value'].values[0]
        result_df["KF1 Result"] = ((df3_result * float(value_kf1))).round(2)

        value_kf2 = invoice_factor_df.loc[invoice_factor_df['category'] == kf2_category_to_search, 'value'].values[0]
        result_df["KF2 Result"] = ((df3_result * float(value_kf2))).round(2)

        value_kf3 = invoice_factor_df.loc[invoice_factor_df['category'] == kf3_category_to_search, 'value'].values[0]
        result_df["KF3 Result"] = ((df3_result * float(value_kf3))).round(2)

        value_kf4 = invoice_factor_df.loc[invoice_factor_df['category'] == kf4_category_to_search, 'value'].values[0]
        result_df["KF4 Result"] = ((df3_result * float(value_kf4))).round(2)

        value_kf5 = invoice_factor_df.loc[invoice_factor_df['category'] == kf5_category_to_search, 'value'].values[0]
        result_df["KF5 Result"] = ((df3_result * float(value_kf5))).round(2)

        result_df["KF Total Result"] = (result_df["KF1 Result"] + result_df["KF2 Result"] + result_df["KF3 Result"] + result_df["KF4 Result"] + result_df["KF5 Result"]).round(2)

        global grand_total_usage
        grand_total_usage = result_df["KF Total Result"] + df3_result

        result_df["DF3"]= value_df3
        result_df["DF3 Result"]= df3_result.round(2)
        result_df["Grand Total"]= grand_total_usage.round(2)

        desired_column_order = ['Counter ID', 'First Reading Date', 'Last Reading Date', 'Reading',
                        'Category', 'Customer', 'Calculated Total Reading', 'Adjusted Reading',
                        'Invoice Total Usage', 'DF1', 'DF2 Result', 'DF3',
                        'DF3 Result','KF1 Result', 'KF2 Result',
                        'KF3 Result', 'KF4 Result', 'KF5 Result', 'KF Total Result',  'Grand Total']

        result_df= result_df[desired_column_order]      


        print("en son")
        print(result_df)

  
        print(result_df.columns)
        print("MERIH BURDA BITTI")
        
        

        #this is needed
        #customer_data_sum_df.reset_index(inplace=True)

        # Clear existing table data
        invoice_table.delete(*invoice_table.get_children())
            
        # Populate the table with filtered data
        for index, row in result_df.iterrows():
            invoice_table.insert("", "end", values=row.tolist())

    def customer_data_print():

        # Create a PDF instance
        pdf = FPDF()
        pdf.add_page()

        client_name = selected_assignment
        file_datetime = datetime.now().strftime("%Y-%m-%d")

        # Load the logo image
        try:
            print_logo = Image.open(image_path)
            tk_print_logo = ImageTk.PhotoImage(print_logo)
        
            pdf.image(image_path, 10, 10, 66, 0)  # Adjust the position and size of the logo
        except Exception as e:
            print(e)
            pass
                
        # Title
        pdf.set_font('Arial', 'B', 16)
        # Empty cell for logo spacing
        pdf.cell(1, 50, '', 0, 0)  # Adjust the height to create space for the logo (if needed)
        pdf.cell(0, 30, 'Invoice', 0, 1, 'C')  # Title

        # Set font and size for the main content
        pdf.set_font('Arial', '', 12)

        # Define the width of each vertical block
        block_width = 80  # Adjust the width as needed

        # Header vertical block (left)
        start_date_input_date_obj = datetime.strptime(start_date_input, "%Y-%m-%d")
        start_date_input_formatted_date = start_date_input_date_obj.strftime("%B %d, %Y")

        end_date_input_date_obj = datetime.strptime(end_date_input, "%Y-%m-%d")
        end_date_input_formatted_date = end_date_input_date_obj.strftime("%B %d, %Y")

        file_datetime_date_obj = datetime.strptime(file_datetime, "%Y-%m-%d")
        file_datetime_formatted_date = file_datetime_date_obj.strftime("%B %d, %Y")

        
        pdf.cell(block_width, 0, f'Project: {project_name}', 0, 0, 'L')  # Project Name
        pdf.ln(5)
        pdf.cell(block_width, 0, f'Client: {client_name}', 0, 0, 'L')  # Client Name
        pdf.ln(5)
        pdf.cell(block_width, 0, f'Invoice Type: {fatura_type}', 0, 0, 'L')  # Fatura Type
        pdf.ln(5)
        pdf.cell(block_width, 0, f'Invoice Created at: {file_datetime_formatted_date}', 0, 0, 'L')  # Created at
        pdf.ln(5)
        pdf.cell(block_width, 0, f'Invoice Start Date: {start_date_input_formatted_date}', 0, 0, 'L')  # Start Date (Note: Changed 0 to 0 for horizontal position)
        pdf.ln(5)
        pdf.cell(block_width, 0, f'Invoice End Date: {end_date_input_formatted_date}', 0, 0, 'L')  # End Date
        pdf.ln(5)

        pdf.ln(10)

        first_reading_date_date_obj = datetime.strptime(first_reading_date, "%Y-%m-%dT%H:%M:%S")
        first_reading_date_formatted_date = first_reading_date_date_obj.strftime("%B %d, %Y")

        last_reading_date_date_obj = datetime.strptime(last_reading_date, "%Y-%m-%dT%H:%M:%S")
        last_reading_date_formatted_date = last_reading_date_date_obj.strftime("%B %d, %Y")

        pdf.cell(block_width, 0, f'First Reading Date: {first_reading_date_formatted_date}', 0, 0, 'L')  # First Reading Date
        pdf.ln(5)
        pdf.cell(block_width, 0, f'Last Reading Date: {last_reading_date_formatted_date}', 0, 0, 'L')  # Last Reading Date


        pdf.ln(10)

        # Iterate through the DataFrame
        for index, row in result_df.iterrows():
            print_counter_id = row["Counter ID"]
            print_first_reading_date = row["First Reading Date"]
            print_last_reading_date = row["Last Reading Date"]
            print_reading = row["Reading"]
            print_category = row["Category"]
            print_customer = row["Customer"]
            print_calculated_total_reading = row["Calculated Total Reading"]
            print_adjusted_reading = row["Adjusted Reading"]
            print_invoice_total_usage = row["Invoice Total Usage"]
            print_df1 = row["DF1"]
            print_df2_result = row["DF2 Result"]
            print_kf1_result = row["KF1 Result"]
            print_kf2_result = row["KF2 Result"]
            print_kf3_result = row["KF3 Result"]
            print_kf4_result = row["KF4 Result"]
            print_kf5_result = row["KF5 Result"]
            print_kf_total_result = row["KF Total Result"]
            print_df3= row["DF3"]
            print_df3_result= row["DF3 Result"]
            grand_total_print= row["Grand Total"]

            x = 10  # Adjust the x-position as needed

            pdf.ln(5)
            pdf.set_xy(x, pdf.get_y())  # Use the current y-position
            pdf.cell(block_width, 0, f'Counter ID: {print_counter_id}', 0, 0, 'L')  # 
            pdf.set_x(x + block_width)
            
            if fatura_type == "Water":
                unit = "Cubic Meters (m³)"
            elif fatura_type == "Electric":
                unit = "Kilowatts (kW)"
            elif fatura_type == "Gas":
                unit = "Cubic Meters (m³)"
            elif fatura_type == "Caloriemeter Hot":
                unit = "Kilocalorie (kcal)"
            elif fatura_type == "Caloriemeter Cold":
                unit = "Kilocalorie (kcal)"

            #pdf.cell(block_width, 0, f'Reading Unit: {unit}', 0, 1, 'L') 
    
            # Add more lines below the cells while maintaining the side-by-side placement
            pdf.ln(5)
            pdf.set_xy(x, pdf.get_y())  # Use the current y-position
            pdf.cell(block_width, 0, f'Actual Raw Reading: {print_reading} {unit}', 0, 0, 'L')  # 
            
            pdf.set_x(x + block_width)
            pdf.ln(5)
            pdf.cell(block_width, 0, f'Calculated Total Reading: {print_calculated_total_reading} {unit}', 0, 0, 'L') 
            #pdf.cell(block_width, 0, f'Source Invoice Total Usage: {print_invoice_total_usage} {unit}', 0, 1, 'L') 
            
            pdf.set_x(x + block_width)
            pdf.ln(5)
            pdf.cell(block_width, 0, f'Source Invoice Total Usage: {print_invoice_total_usage} {unit}', 0, 0, 'L') 
            
            
            #pdf.ln(5)
            #pdf.set_xy(x, pdf.get_y())  # Use the current y-position
            #pdf.cell(block_width, 0, f'Calculated Total Reading: {print_calculated_total_reading} {unit}', 0, 0, 'L')  
             

             
            # Add even more lines 
            pdf.ln(10)
            pdf.set_xy(x, pdf.get_y())  # Use the current y-position
            pdf.cell(block_width, 0, f'DF1: {print_df1}', 0, 0, 'L')  
            pdf.set_x(x + block_width)
            pdf.cell(block_width, 0, f'DF1 Result: {print_adjusted_reading} {unit}', 0, 1, 'L')
              
            pdf.ln(5)
            pdf.set_xy(x, pdf.get_y())  # Use the current y-position
            pdf.cell(block_width, 0, f'DF2: {value_df2}', 0, 0, 'L')  
            pdf.set_x(x + block_width)
            pdf.cell(block_width, 0, f'DF 2 Result: {print_df2_result} {unit}', 0, 1, 'L') 

            pdf.ln(5)
            pdf.set_xy(x, pdf.get_y())  # Use the current y-position
            pdf.cell(block_width, 0, f'Unit-Cost per: {print_df3} {currency} / {unit}', 0, 0, 'L') 
            pdf.set_x(x + block_width)
            pdf.cell(block_width, 0, f'Total Raw Cost: {print_df3_result} {currency}', 0, 1, 'L')



            pdf.ln(5)
            pdf.ln(5)
            pdf.set_xy(x, pdf.get_y())  # Use the current y-position
            pdf.cell(block_width, 0, f'KF 1 Result: {print_kf1_result} {currency}', 0, 0, 'L') 
            pdf.set_x(x + block_width)
            pdf.cell(block_width, 0, f'KF 4 Result: {print_kf4_result} {currency}', 0, 0, 'L')
        
            pdf.ln(5)
            pdf.set_xy(x, pdf.get_y())  # Use the current y-position
            pdf.cell(block_width, 0, f'KF 2 Result: {print_kf2_result} {currency}', 0, 0, 'L') 
            pdf.set_x(x + block_width)
            pdf.cell(block_width, 0, f'KF 5 Result: {print_kf5_result} {currency}', 0, 0, 'L')
            
            pdf.ln(5)
            pdf.set_xy(x, pdf.get_y())  # Use the current y-position
            pdf.cell(block_width, 0, f'KF 3 Result: {print_kf3_result} {currency}', 0, 0, 'L')
            pdf.set_x(x + block_width)
            pdf.cell(block_width, 0, f'KF Total Result: {print_kf_total_result} {currency}', 0, 0, 'L') 
            
            
            pdf.ln(5)
            pdf.ln(5)
            pdf.set_xy(x, pdf.get_y())  # Use the current y-position
            pdf.cell(block_width, 0, f'Invoice Total: {grand_total_print} {currency}', 0, 0, 'L')
            
             

            # Add even more lines 
            #pdf.ln(5)
            #pdf.ln(5)
            #pdf.set_xy(x, pdf.get_y())  # Use the current y-position
            #pdf.cell(block_width, 0, 'Additional Line 3 for Item 1', 0, 0, 'L')  # left
            #pdf.set_x(x + block_width)
            #pdf.cell(block_width, 0, 'Additional Line 3 for Item 2', 0, 1, 'L')  # right

        # Specify the PDF file name

        filename = f"{client_name} - {fatura_type} Invoice {file_datetime}.pdf"

        # Construct the full PDF path
        desktop_path = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
        pdf_path = os.path.join(desktop_path, filename)

        try:
            # Attempt to save the PDF
            pdf.output(pdf_path, 'F')
            messagebox.showinfo("Print", "Your invoice has been saved on Desktop!")
        except Exception as e:
            # Handle the exception if there was an issue with saving the PDF
            print(f"Error: {str(e)}")
            messagebox.showerror("Error", {str(e)})

    def all_data_get_selected_start_date(all_data_start_text_widget):
        global all_data_start_date_input
        all_data_selected_date = cal.selection_get()
        all_data_start_text_widget.delete(1.0, tk.END)  # Clear previous content
        all_data_start_text_widget.insert(tk.END, str(all_data_selected_date))
        dialog.destroy()  # Close the dialog window
        all_data_start_date_input = all_data_start_text_widget.get(1.0, tk.END).strip()
        
    def all_data_get_selected_end_date(all_data_end_text_widget):
        global all_data_end_date_input
        all_data_selected_date = cal.selection_get()
        all_data_end_text_widget.delete(1.0, tk.END)  # Clear previous content
        all_data_end_text_widget.insert(tk.END, str(all_data_selected_date))
        dialog.destroy()  # Close the dialog window
        all_data_end_date_input = all_data_end_text_widget.get(1.0, tk.END).strip()

    def all_data_open_start_date_picker(all_data_start_text_widget):
        global dialog, cal
        dialog = tk.Toplevel(mainwindow)
        dialog.title("Select Start Date")
        cal = Calendar(dialog, selectmode="day")
        cal.pack(padx=10, pady=10)
        button = tk.Button(dialog, text="Select Start Date", command=lambda: all_data_get_selected_start_date(all_data_start_text_widget))
        button.pack(pady=5)

    def all_data_open_end_date_picker(all_data_end_text_widget):
        global dialog, cal
        dialog = tk.Toplevel(mainwindow)
        dialog.title("Select End Date")
        cal = Calendar(dialog, selectmode="day")
        cal.pack(padx=10, pady=10)
        button = tk.Button(dialog, text="Select End Date", command=lambda: all_data_get_selected_end_date(all_data_end_text_widget))
        button.pack(pady=5)

    def all_data_prep():
        global all_data_result_df  # Declare agg_data_df as a global variable
        
        # Extract the year, month, and day using string manipulation
        all_data_start_year = int(all_data_start_date_input[:4])
        all_data_start_month = int(all_data_start_date_input[5:7])
        all_data_start_day = int(all_data_start_date_input[8:])

        all_data_end_year = int(all_data_end_date_input[:4])
        all_data_end_month = int(all_data_end_date_input[5:7])
        all_data_end_day = int(all_data_end_date_input[8:])

        all_data_start_time = datetime(all_data_start_year, all_data_start_month, all_data_start_day, 00, 00,00)
        all_data_finish_time = datetime(all_data_end_year, all_data_end_month, all_data_end_day, 23, 59, 59)

        #start 1 feb 2023
        #638108064000000000

        #convert start time to ticks
        t1 = datetime(1, 1, 1)
        seconds3 = (all_data_start_time - t1).total_seconds()
        ticks3 = seconds3 * 10**7
        all_data_starttimeticks = Decimal(ticks3)


        #convert finish time to ticks
        seconds4 = (all_data_finish_time - t1).total_seconds()
        ticks4 = seconds4 * 10**7
        all_data_finishtimeticks = Decimal(ticks4)


        all_data_query = "SELECT Id, Name, Description, Category, Assignment FROM sayac_assignment"
        all_data_sqldf = pd.read_sql(all_data_query, con=engine)
        
        # Check if all_data_sqldf is empty (has no rows)
        if all_data_sqldf.empty:
            messagebox.showinfo("Empty Selection", "The selection you made does not have any data.")
            return  # Exit the function if it's empty

        all_data_id_list = all_data_sqldf['Id'].tolist()
        all_data_df = pd.DataFrame()

        with requests.Session() as s:
            loginresponse = s.post(apiurl, data=apipayload)
            for object in all_data_id_list:
                #get AGGREGATED HISTORICAL DATA here inside the session
                r = s.get(api_command_url+"AggregatedData?options.objectId="+str(object)+"&options.dateFrom="+str(all_data_starttimeticks)+"&options.dateTo="+str(all_data_finishtimeticks)+"&options.pageNumber=1&options.itemsPerPage=10000&options.aggregationType=AVG&options.aggregationLevel=Day")
                text_data = r.text
                json_data = json.loads(text_data)
                mydata = json_data["AggregatedDataValues"]
                all_data_newdf = pd.DataFrame(mydata)
                all_data_df=pd.concat([all_data_df,all_data_newdf])
            all_data_df=all_data_df.rename(columns = {'AggregatedValue':'Customer Usage'})
            #df1 = df1.stack().str.replace(',','.').unstack()

            #rework the columns
            all_data_df.drop('AggregationFunctionName', axis=1, inplace=True)
            all_data_df.drop('AggregationTypeName', axis=1, inplace=True)
            all_data_df.drop('NrOccurrences', axis=1, inplace=True)
            all_data_df.drop('IsComplete', axis=1, inplace=True)
            all_data_df.drop('Id', axis=1, inplace=True)
            all_data_df.drop('AggregationLevelName', axis=1, inplace=True)
            all_data_df=all_data_df.rename(columns = {'DataObjectID':'Id'})
            all_data_df=all_data_df.rename(columns = {'CalculationTimestamp':'Date'})
            all_data_df = all_data_df[['Id', 'Date', 'Customer Usage']]
            all_data_df = all_data_df.reset_index(drop=True)  # Drop the index
            all_data_df["Customer Usage"] = all_data_df["Customer Usage"].round(0)

        # Sort the DataFrame by 'ID' and 'Date'
        all_data_result_df = all_data_df.sort_values(by=['Id'])

        # Merge the DataFrames based on the 'id' column
        merged_df = all_data_result_df.merge(all_data_sqldf, on='Id', how='left')

        # Select the columns you want to bring into 'all_data_result_df'
        selected_columns = ['Name', 'Description', 'Category', 'Assignment']

        # Add the selected columns to 'all_data_result_df'
        for column in selected_columns:
            all_data_result_df[column] = merged_df[column]


        print("All df")
        print(all_data_result_df)


        messagebox.showinfo("Data", "All Counter Data has been generated.")


        # Clear existing table data
        #all_data_table.delete(*all_data_table.get_children())
            
        # Populate the table with filtered data
        #for index, row in all_data_sum_df.iterrows():
        #    all_data_table.insert("", "end", values=row.tolist())

    def all_data_print():
        file_datetime = datetime.now().strftime("%Y-%m-%d")

        try:
            # Assuming all_data_result_df is your DataFrame
            filename = f"All Data Invoice {file_datetime}.csv"
            desktop_path = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
            csv_path = os.path.join(desktop_path, filename)
            
            all_data_result_df.to_csv(csv_path, index=False)
            
            messagebox.showinfo("Print", f"Your invoice has been saved as '{filename}' on the Desktop!")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")

    mainwindow = tk.Tk()
    mainwindow.title("SBC Invoice Program")
    mainwindow.geometry("1800x600")

    # Set the window icon
    #mainwindow.iconphoto(True, ImageTk.PhotoImage(icon))

    tab_control_frame = tk.Frame(mainwindow)
    tab_control_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    tab_control = ttk.Notebook(tab_control_frame)
    tab0 = ttk.Frame(tab_control)
    tab1 = ttk.Frame(tab_control)
    tab2 = ttk.Frame(tab_control)
    tab3 = ttk.Frame(tab_control)
    tab4 = ttk.Frame(tab_control)

    tab_control.add(tab0, text='  SETUP  ')
    tab_control.add(tab1, text='  ASSIGNMENT  ')
    tab_control.add(tab2, text=' INVOICE FACTORS ')
    tab_control.add(tab3, text=' CALCULATION ')
    tab_control.add(tab4, text=' ALL DATA EXPORT')
    tab_control.pack(expand=1, fill='both')



    #setup tab

    # Main setup frame
    setup_frame = tk.Frame(tab0)
    setup_frame.pack()  # Add padding as needed

    setup_frameA = tk.Frame(setup_frame)
    setup_frameA.pack(side='left')  # Add padding as needed

    setup_frameB = tk.Frame(setup_frame)
    setup_frameB.pack(side='left',padx=20)  # Add padding as needed

    blank_label_1A = tk.Label(setup_frameA, text="")
    blank_label_1A.pack()    

    blank_label_1B = tk.Label(setup_frameB, text="")
    blank_label_1B.pack()   

    #info part  
    info_api_label = tk.Label(setup_frameA, text="IP Address", font=('Arial', 14, 'bold'))
    info_api_label.pack(pady=1)    
    
    # Extract the IP address using substring operations
    start_index = api_command_url.find('//') + 2  # Find the index after the double slashes
    end_index = api_command_url.find('/', start_index)  # Find the index of the next forward slash
    shownapiip = api_command_url[start_index:end_index]
    
    info_api = tk.Label(setup_frameA, text= shownapiip, font=('Arial', 10,))
    info_api.pack(pady=5)
    
    info_sql_label = tk.Label(setup_frameA, text="SQL SERVER" , font=('Arial', 14, 'bold'))
    info_sql_label.pack(pady=1)    

    info_sql = tk.Label(setup_frameA, text= sqlserver, font=('Arial', 10))
    info_sql.pack()

    counter_label = tk.Label(setup_frameB, text='Counter Object Name', font=('Arial', 14, 'bold'))
    counter_label.pack()

    explanation_counter_label = tk.Label(setup_frameB, text='Ex: "CNT"', font=('Arial', 9))
    explanation_counter_label.pack()

    counter_entry = tk.Entry(setup_frameB)
    counter_entry.pack()  # Add padding as needed

    blank_label_2 = tk.Label(setup_frameB, text="")
    blank_label_2.pack()
    
    water_label = tk.Label(setup_frameB, text='Water Object Name', font=('Arial', 10, 'bold'))
    water_label.pack()

    explanation_water_label = tk.Label(setup_frameB, text='Ex: "<W<"', font=('Arial', 8))
    explanation_water_label.pack()

    water_entry = tk.Entry(setup_frameB)
    water_entry.pack()  # Add padding as needed

    gas_label = tk.Label(setup_frameB, text='Gas Object Name', font=('Arial', 10, 'bold'))
    gas_label.pack()

    explanation_gas_label = tk.Label(setup_frameB, text='Ex: "<G<"', font=('Arial', 8))
    explanation_gas_label.pack()

    gas_entry = tk.Entry(setup_frameB)
    gas_entry.pack()  # Add padding as needed

    electric_label = tk.Label(setup_frameB, text='Electric Object Name', font=('Arial', 10, 'bold'))
    electric_label.pack()

    explanation_electric_label = tk.Label(setup_frameB, text='Ex: "<E<"', font=('Arial', 8))
    explanation_electric_label.pack()

    electric_entry = tk.Entry(setup_frameB)
    electric_entry.pack()  # Add padding as needed

    caloriemeter_hot_label = tk.Label(setup_frameB, text='Caloriemeter Hot Object Name', font=('Arial', 10, 'bold'))
    caloriemeter_hot_label.pack()

    explanation_caloriemeter_hot_label = tk.Label(setup_frameB, text='Ex: "<CH<"', font=('Arial', 8))
    explanation_caloriemeter_hot_label.pack()

    caloriemeter_hot_entry = tk.Entry(setup_frameB)
    caloriemeter_hot_entry.pack()  # Add padding as needed

    caloriemeter_cold_label = tk.Label(setup_frameB, text='Caloriemeter Cold Object Name', font=('Arial', 10, 'bold'))
    caloriemeter_cold_label.pack()

    explanation_caloriemeter_cold_label = tk.Label(setup_frameB, text='Ex: "<CC<"', font=('Arial', 8))
    explanation_caloriemeter_cold_label.pack()

    caloriemeter_cold_entry = tk.Entry(setup_frameB)
    caloriemeter_cold_entry.pack()  # Add padding as needed

    setup_get_from_sql_button = tk.Button(setup_frameB, text="Get from SQL", command=lambda:setup_get_from_sql(engine,session))
    setup_get_from_sql_button.pack(pady=5)

    setup_post_to_sql_button = tk.Button(setup_frameB, text="Post To SQL", command=lambda:setup_post_to_sql(engine,session))
    setup_post_to_sql_button.pack(pady=2)

    #assignment table
    assignment_table_frame = tk.Frame(tab1)
    assignment_table_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    sayac_table = ttk.Treeview(assignment_table_frame, columns=("Id", "Name", "Description", "Category", "Assignment"))
    sayac_table.heading("Id", text="Id")
    sayac_table.heading("Name", text="Name")
    sayac_table.heading("Description", text="Description")
    sayac_table.heading("Category", text="Category")
    sayac_table.heading("Assignment", text="Assignment")
    sayac_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True,pady=10)
    # Configure column anchors to center the information
    sayac_table.column("Id", anchor="center")
    sayac_table.column("Name", anchor="center")
    sayac_table.column("Description", anchor="center")
    sayac_table.column("Category", anchor="center")
    sayac_table.column("Assignment", anchor="center")
    sayac_table.column("#0", width = 0, stretch = "no")

    sayac_scrollbar = ttk.Scrollbar(assignment_table_frame, orient=tk.VERTICAL, command=sayac_table.yview)
    sayac_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    sayac_table.configure(yscrollcommand=sayac_scrollbar.set)


    fetch_button = tk.Button(tab1, text="Fetch API Data", command=fetch_assignment_api_data)
    fetch_button.pack(pady=2)

    assignment_button_frame = tk.Frame(tab1)
    assignment_button_frame.pack()  # Add padding as needed

    assignment_button_frameA = tk.Frame(assignment_button_frame)
    assignment_button_frameA.pack(side='left')  # Add padding as needed

    assignment_button_frameB = tk.Frame(assignment_button_frame)
    assignment_button_frameB.pack(side='left')  # Add padding as needed

    assignment_entry = tk.Entry(assignment_button_frameA)
    assignment_entry.pack(pady=2)

    update_button = tk.Button(assignment_button_frameB, text="Update Assignment", command=update_assignment_selected_rows)
    update_button.pack(side=tk.LEFT,pady=2)

    assignment_sql_button_frame = tk.Frame(tab1)
    assignment_sql_button_frame.pack()  # Add padding as needed

    assignment_sql_button_frameA = tk.Frame(assignment_sql_button_frame)
    assignment_sql_button_frameA.pack(side='left')  # Add padding as needed

    assignment_sql_button_frameB = tk.Frame(assignment_sql_button_frame)
    assignment_sql_button_frameB.pack(side='left')  # Add padding as needed

    assignment_main_counter_button = tk.Button(assignment_sql_button_frameA, text="Assign Main Counter", command=update_assignment_main_counter)
    assignment_main_counter_button.pack(pady=2)

    assignment_common_counter_button = tk.Button(assignment_sql_button_frameB, text="Assign Common Counter", command=update_assignment_common_counter)
    assignment_common_counter_button.pack(pady=2)

    assignment_get_from_sql_button = tk.Button(assignment_sql_button_frameA, text="Get from SQL", command=assignment_get_from_sql)
    assignment_get_from_sql_button.pack(pady=2)

    assignment_post_to_sql_button = tk.Button(assignment_sql_button_frameB, text="Post To SQL", command=assignment_post_to_sql)
    assignment_post_to_sql_button.pack(pady=2)

    # Invoice Factors
    category_frame = tk.Frame(tab2)
    category_frame.pack(pady=10)  # Add padding as needed

    button_frame = tk.Frame(tab2)
    button_frame.pack(pady=10)

    # Invoice Factors Water
    category_frame_inner_1 = tk.Frame(category_frame)
    category_frame_inner_1.pack(side='left',padx=5)  # Add padding as needed

    category_frame_inner_1A = tk.Frame(category_frame_inner_1)
    category_frame_inner_1A.pack(side='left')  # Add padding as needed

    category_frame_inner_1B = tk.Frame(category_frame_inner_1)
    category_frame_inner_1B.pack(side='left')  # Add padding as needed

    category_label_WA = tk.Label(category_frame_inner_1A, text='Water', font=('Arial', 10, 'bold'), anchor='center')
    category_label_WA.pack()

    category_label_WB = tk.Label(category_frame_inner_1B, text='', font=('Arial', 10, 'bold'), anchor='center')
    category_label_WB.pack()

    name_df_W1 = tk.Label(category_frame_inner_1A, text='DF 1 Name', font=('Arial', 8))
    name_df_W1.pack()

    name_box_df_W1 = tk.Entry(category_frame_inner_1A,font=('Arial', 8), width=15, bg="#D3D3D3")
    name_box_df_W1.pack()  # Add padding as needed

    value_df_W1 = tk.Label(category_frame_inner_1B, text='DF 1 Value',font=('Arial', 8))
    value_df_W1.pack()

    value_box_df_W1 = tk.Entry(category_frame_inner_1B,font=('Arial', 8), width=15, bg="#D3D3D3")
    value_box_df_W1.pack()  # Add padding as needed

    name_df_W2 = tk.Label(category_frame_inner_1A, text='DF 2 Name', font=('Arial', 8))
    name_df_W2.pack()

    name_box_df_W2 = tk.Entry(category_frame_inner_1A,font=('Arial', 8), width=15)
    name_box_df_W2.pack()  # Add padding as needed

    value_df_W2 = tk.Label(category_frame_inner_1B, text='DF 2 Value Default=1', font=('Arial', 8))
    value_df_W2.pack()

    value_box_df_W2 = tk.Entry(category_frame_inner_1B,font=('Arial', 8), width=15)
    value_box_df_W2.pack()  # Add padding as needed

    blank_label_W1A = tk.Label(category_frame_inner_1A, text="", font=('Arial', 8))
    blank_label_W1A.pack()

    blank_label_W1B = tk.Label(category_frame_inner_1B, text="", font=('Arial', 8))
    blank_label_W1B.pack()       

    name_kf_W1 = tk.Label(category_frame_inner_1A, text='KF 1 Name', font=('Arial', 8))
    name_kf_W1.pack()

    name_box_kf_W1 = tk.Entry(category_frame_inner_1A,font=('Arial', 8), width=15)
    name_box_kf_W1.pack()  # Add padding as needed

    value_kf_W1 = tk.Label(category_frame_inner_1B, text='KF 1 Value (%) Default=0', font=('Arial', 8))
    value_kf_W1.pack()

    value_box_kf_W1 = tk.Entry(category_frame_inner_1B,font=('Arial', 8), width=15)
    value_box_kf_W1.pack()  # Add padding as needed

    name_kf_W2 = tk.Label(category_frame_inner_1A, text='KF 2 Name', font=('Arial', 8))
    name_kf_W2.pack()

    name_box_kf_W2 = tk.Entry(category_frame_inner_1A,font=('Arial', 8), width=15)
    name_box_kf_W2.pack()  # Add padding as needed

    value_kf_W2 = tk.Label(category_frame_inner_1B, text='KF 2 Value (%) Default=0', font=('Arial', 8))
    value_kf_W2.pack()

    value_box_kf_W2 = tk.Entry(category_frame_inner_1B,font=('Arial', 8), width=15)
    value_box_kf_W2.pack()  # Add padding as needed

    name_kf_W3 = tk.Label(category_frame_inner_1A, text='KF 3 Name', font=('Arial', 8))
    name_kf_W3.pack()

    name_box_kf_W3 = tk.Entry(category_frame_inner_1A,font=('Arial', 8), width=15)
    name_box_kf_W3.pack()  # Add padding as needed

    value_kf_W3 = tk.Label(category_frame_inner_1B, text='KF 3 Value (%) Default=0', font=('Arial', 8))
    value_kf_W3.pack()

    value_box_kf_W3 = tk.Entry(category_frame_inner_1B,font=('Arial', 8), width=15)
    value_box_kf_W3.pack()  # Add padding as needed

    name_kf_W4 = tk.Label(category_frame_inner_1A, text='KF 4 Name', font=('Arial', 8))
    name_kf_W4.pack()

    name_box_kf_W4 = tk.Entry(category_frame_inner_1A,font=('Arial', 8), width=15)
    name_box_kf_W4.pack()  # Add padding as needed

    value_kf_W4 = tk.Label(category_frame_inner_1B, text='KF 4 Value (%) Default=0', font=('Arial', 8))
    value_kf_W4.pack()

    value_box_kf_W4 = tk.Entry(category_frame_inner_1B,font=('Arial', 8), width=15)
    value_box_kf_W4.pack()  # Add padding as needed

    name_kf_W5 = tk.Label(category_frame_inner_1A, text='KF 5 Name', font=('Arial', 8))
    name_kf_W5.pack()

    name_box_kf_W5 = tk.Entry(category_frame_inner_1A,font=('Arial', 8), width=15)
    name_box_kf_W5.pack()  # Add padding as needed

    value_kf_W5 = tk.Label(category_frame_inner_1B, text='KF 5 Value (%) Default=0', font=('Arial', 8))
    value_kf_W5.pack()

    value_box_kf_W5 = tk.Entry(category_frame_inner_1B,font=('Arial', 8), width=15)
    value_box_kf_W5.pack()  # Add padding as needed

   # Invoice Factors Electric
    category_frame_inner_2 = tk.Frame(category_frame)
    category_frame_inner_2.pack(side='left',padx=5)  # Add padding as needed

    category_frame_inner_2A = tk.Frame(category_frame_inner_2)
    category_frame_inner_2A.pack(side='left')  # Add padding as needed

    category_frame_inner_2B = tk.Frame(category_frame_inner_2)
    category_frame_inner_2B.pack(side='left')  # Add padding as needed

    category_label_EA = tk.Label(category_frame_inner_2A, text='Electric', font=('Arial', 10, 'bold'))
    category_label_EA.pack()

    category_label_EB = tk.Label(category_frame_inner_2B, text='', font=('Arial', 10, 'bold'))
    category_label_EB.pack()

    name_df_E1 = tk.Label(category_frame_inner_2A, text='DF 1', font=('Arial', 8))
    name_df_E1.pack()

    name_box_df_E1 = tk.Entry(category_frame_inner_2A,font=('Arial', 8), width=15, bg="#D3D3D3")
    name_box_df_E1.pack()  # Add padding as needed

    value_df_E1 = tk.Label(category_frame_inner_2B, text='DF 1 Value', font=('Arial', 8))
    value_df_E1.pack()

    value_box_df_E1 = tk.Entry(category_frame_inner_2B,font=('Arial', 8), width=15, bg="#D3D3D3")
    value_box_df_E1.pack()  # Add padding as needed

    name_df_E2 = tk.Label(category_frame_inner_2A, text='DF 2 Name', font=('Arial', 8))
    name_df_E2.pack()

    name_box_df_E2 = tk.Entry(category_frame_inner_2A,font=('Arial', 8), width=15)
    name_box_df_E2.pack()  # Add padding as needed

    value_df_E2 = tk.Label(category_frame_inner_2B, text='DF 2 Value Default=1', font=('Arial', 8))
    value_df_E2.pack()

    value_box_df_E2 = tk.Entry(category_frame_inner_2B,font=('Arial', 8), width=15)
    value_box_df_E2.pack()  # Add padding as needed

    blank_label_E1A = tk.Label(category_frame_inner_2A, text="", font=('Arial', 8))
    blank_label_E1A.pack()    

    blank_label_E1B = tk.Label(category_frame_inner_2B, text="", font=('Arial', 8))
    blank_label_E1B.pack()    

    name_kf_E1 = tk.Label(category_frame_inner_2A, text='KF 1 Name', font=('Arial', 8))
    name_kf_E1.pack()

    name_box_kf_E1 = tk.Entry(category_frame_inner_2A,font=('Arial', 8), width=15)
    name_box_kf_E1.pack()  # Add padding as needed

    value_kf_E1 = tk.Label(category_frame_inner_2B, text='KF 1 Value (%) Default=0', font=('Arial', 8))
    value_kf_E1.pack()

    value_box_kf_E1 = tk.Entry(category_frame_inner_2B,font=('Arial', 8), width=15)
    value_box_kf_E1.pack()  # Add padding as needed

    name_kf_E2 = tk.Label(category_frame_inner_2A, text='KF 2 Name', font=('Arial', 8))
    name_kf_E2.pack()

    name_box_kf_E2 = tk.Entry(category_frame_inner_2A,font=('Arial', 8), width=15)
    name_box_kf_E2.pack()  # Add padding as needed

    value_kf_E2 = tk.Label(category_frame_inner_2B, text='KF 2 Value (%) Default=0', font=('Arial', 8))
    value_kf_E2.pack()

    value_box_kf_E2 = tk.Entry(category_frame_inner_2B,font=('Arial', 8), width=15)
    value_box_kf_E2.pack()  # Add padding as needed

    name_kf_E3 = tk.Label(category_frame_inner_2A, text='KF 3 Name', font=('Arial', 8))
    name_kf_E3.pack()

    name_box_kf_E3 = tk.Entry(category_frame_inner_2A,font=('Arial', 8), width=15)
    name_box_kf_E3.pack()  # Add padding as needed

    value_kf_E3 = tk.Label(category_frame_inner_2B, text='KF 3 Value (%) Default=0', font=('Arial', 8))
    value_kf_E3.pack()

    value_box_kf_E3 = tk.Entry(category_frame_inner_2B,font=('Arial', 8), width=15)
    value_box_kf_E3.pack()  # Add padding as needed

    name_kf_E4 = tk.Label(category_frame_inner_2A, text='KF 4 Name', font=('Arial', 8))
    name_kf_E4.pack()

    name_box_kf_E4 = tk.Entry(category_frame_inner_2A,font=('Arial', 8), width=15)
    name_box_kf_E4.pack()  # Add padding as needed

    value_kf_E4 = tk.Label(category_frame_inner_2B, text='KF 4 Value (%) Default=0', font=('Arial', 8))
    value_kf_E4.pack()

    value_box_kf_E4 = tk.Entry(category_frame_inner_2B,font=('Arial', 8), width=15)
    value_box_kf_E4.pack()  # Add padding as needed

    name_kf_E5 = tk.Label(category_frame_inner_2A, text='KF 5 Name', font=('Arial', 8))
    name_kf_E5.pack()

    name_box_kf_E5 = tk.Entry(category_frame_inner_2A,font=('Arial', 8), width=15)
    name_box_kf_E5.pack()  # Add padding as needed

    value_kf_E5 = tk.Label(category_frame_inner_2B, text='KF 5 Value (%) Default=0', font=('Arial', 8))
    value_kf_E5.pack()

    value_box_kf_E5 = tk.Entry(category_frame_inner_2B,font=('Arial', 8), width=15)
    value_box_kf_E5.pack()  # Add padding as needed

  # Invoice Factors Gas
    category_frame_inner_3 = tk.Frame(category_frame)
    category_frame_inner_3.pack(side='left',padx=5)  # Add padding as needed

    category_frame_inner_3A = tk.Frame(category_frame_inner_3)
    category_frame_inner_3A.pack(side='left')  # Add padding as needed

    category_frame_inner_3B = tk.Frame(category_frame_inner_3)
    category_frame_inner_3B.pack(side='left')  # Add padding as needed

    category_label_GA = tk.Label(category_frame_inner_3A, text='Gas', font=('Arial', 10, 'bold'))
    category_label_GA.pack()

    category_label_GB = tk.Label(category_frame_inner_3B, text='', font=('Arial', 10, 'bold'))
    category_label_GB.pack()

    name_df_G1 = tk.Label(category_frame_inner_3A, text='DF 1', font=('Arial', 8))
    name_df_G1.pack()

    name_box_df_G1 = tk.Entry(category_frame_inner_3A,font=('Arial', 8), width=15, bg="#D3D3D3")
    name_box_df_G1.pack()  # Add padding as needed

    value_df_G1 = tk.Label(category_frame_inner_3B, text='DF 1 Value', font=('Arial', 8))
    value_df_G1.pack()

    value_box_df_G1 = tk.Entry(category_frame_inner_3B,font=('Arial', 8), width=15, bg="#D3D3D3")
    value_box_df_G1.pack()  # Add padding as needed

    name_df_G2 = tk.Label(category_frame_inner_3A, text='DF 2 Name', font=('Arial', 8))
    name_df_G2.pack()

    name_box_df_G2 = tk.Entry(category_frame_inner_3A,font=('Arial', 8), width=15)
    name_box_df_G2.pack()  # Add padding as needed

    value_df_G2 = tk.Label(category_frame_inner_3B, text='DF 2 Value Default=1', font=('Arial', 8))
    value_df_G2.pack()

    value_box_df_G2 = tk.Entry(category_frame_inner_3B,font=('Arial', 8), width=15)
    value_box_df_G2.pack()  # Add padding as needed

    blank_label_G1A = tk.Label(category_frame_inner_3A, text="", font=('Arial', 8))
    blank_label_G1A.pack()    

    blank_label_G1B = tk.Label(category_frame_inner_3B, text="", font=('Arial', 8))
    blank_label_G1B.pack()     

    name_kf_G1 = tk.Label(category_frame_inner_3A, text='KF 1 Name', font=('Arial', 8))
    name_kf_G1.pack()

    name_box_kf_G1 = tk.Entry(category_frame_inner_3A,font=('Arial', 8), width=15)
    name_box_kf_G1.pack()  # Add padding as needed

    value_kf_G1 = tk.Label(category_frame_inner_3B, text='KF 1 Value (%) Default=0', font=('Arial', 8))
    value_kf_G1.pack()

    value_box_kf_G1 = tk.Entry(category_frame_inner_3B,font=('Arial', 8), width=15)
    value_box_kf_G1.pack()  # Add padding as needed

    name_kf_G2 = tk.Label(category_frame_inner_3A, text='KF 2 Name', font=('Arial', 8))
    name_kf_G2.pack()

    name_box_kf_G2 = tk.Entry(category_frame_inner_3A,font=('Arial', 8), width=15)
    name_box_kf_G2.pack()  # Add padding as needed

    value_kf_G2 = tk.Label(category_frame_inner_3B, text='KF 2 Value (%) Default=0', font=('Arial', 8))
    value_kf_G2.pack()

    value_box_kf_G2 = tk.Entry(category_frame_inner_3B,font=('Arial', 8), width=15)
    value_box_kf_G2.pack()  # Add padding as needed

    name_kf_G3 = tk.Label(category_frame_inner_3A, text='KF 3 Name', font=('Arial', 8))
    name_kf_G3.pack()

    name_box_kf_G3 = tk.Entry(category_frame_inner_3A,font=('Arial', 8), width=15)
    name_box_kf_G3.pack()  # Add padding as needed

    value_kf_G3 = tk.Label(category_frame_inner_3B, text='KF 3 Value (%) Default=0', font=('Arial', 8))
    value_kf_G3.pack()

    value_box_kf_G3 = tk.Entry(category_frame_inner_3B,font=('Arial', 8), width=15)
    value_box_kf_G3.pack()  # Add padding as needed

    name_kf_G4 = tk.Label(category_frame_inner_3A, text='KF 4 Name', font=('Arial', 8))
    name_kf_G4.pack()

    name_box_kf_G4 = tk.Entry(category_frame_inner_3A,font=('Arial', 8), width=15)
    name_box_kf_G4.pack()  # Add padding as needed

    value_kf_G4 = tk.Label(category_frame_inner_3B, text='KF 4 Value (%) Default=0', font=('Arial', 8))
    value_kf_G4.pack()

    value_box_kf_G4 = tk.Entry(category_frame_inner_3B,font=('Arial', 8), width=15)
    value_box_kf_G4.pack()  # Add padding as needed

    name_kf_G5 = tk.Label(category_frame_inner_3A, text='KF 5 Name', font=('Arial', 8))
    name_kf_G5.pack()

    name_box_kf_G5 = tk.Entry(category_frame_inner_3A,font=('Arial', 8), width=15)
    name_box_kf_G5.pack()  # Add padding as needed

    value_kf_G5 = tk.Label(category_frame_inner_3B, text='KF 5 Value (%) Default=0', font=('Arial', 8))
    value_kf_G5.pack()

    value_box_kf_G5 = tk.Entry(category_frame_inner_3B,font=('Arial', 8), width=15)
    value_box_kf_G5.pack()  # Add padding as needed


    # Invoice Factors Caloriemeter Hot
    category_frame_inner_4 = tk.Frame(category_frame)
    category_frame_inner_4.pack(side='left',padx=5)  # Add padding as needed

    category_frame_inner_4A = tk.Frame(category_frame_inner_4)
    category_frame_inner_4A.pack(side='left')  # Add padding as needed

    category_frame_inner_4B = tk.Frame(category_frame_inner_4)
    category_frame_inner_4B.pack(side='left')  # Add padding as needed

    category_label_CHA = tk.Label(category_frame_inner_4A, text='Caloriemeter Hot', font=('Arial', 10, 'bold'))
    category_label_CHA.pack()
    
    category_label_CHB = tk.Label(category_frame_inner_4B, text='', font=('Arial', 10, 'bold'))
    category_label_CHB.pack()

    name_df_CH1 = tk.Label(category_frame_inner_4A, text='DF 1', font=('Arial', 8))
    name_df_CH1.pack()

    name_box_df_CH1 = tk.Entry(category_frame_inner_4A,font=('Arial', 8), width=15, bg="#D3D3D3")
    name_box_df_CH1.pack()  # Add padding as needed

    value_df_CH1 = tk.Label(category_frame_inner_4B, text='DF 1 Value', font=('Arial', 8))
    value_df_CH1.pack()

    value_box_df_CH1 = tk.Entry(category_frame_inner_4B,font=('Arial', 8), width=15, bg="#D3D3D3")
    value_box_df_CH1.pack()  # Add padding as needed

    name_df_CH2 = tk.Label(category_frame_inner_4A, text='DF 2 Name', font=('Arial', 8))
    name_df_CH2.pack()

    name_box_df_CH2 = tk.Entry(category_frame_inner_4A,font=('Arial', 8), width=15)
    name_box_df_CH2.pack()  # Add padding as needed

    value_df_CH2 = tk.Label(category_frame_inner_4B, text='DF 2 Value Default=1', font=('Arial', 8))
    value_df_CH2.pack()

    value_box_df_CH2 = tk.Entry(category_frame_inner_4B,font=('Arial', 8), width=15)
    value_box_df_CH2.pack()  # Add padding as needed

    blank_label_CH1A = tk.Label(category_frame_inner_4A, text="", font=('Arial', 8))
    blank_label_CH1A.pack() 

    blank_label_CH1B = tk.Label(category_frame_inner_4B, text="", font=('Arial', 8))
    blank_label_CH1B.pack()       

    name_kf_CH1= tk.Label(category_frame_inner_4A, text='KF 1 Name', font=('Arial', 8))
    name_kf_CH1.pack()

    name_box_kf_CH1 = tk.Entry(category_frame_inner_4A,font=('Arial', 8), width=15)
    name_box_kf_CH1.pack()  # Add padding as needed

    value_kf_CH1 = tk.Label(category_frame_inner_4B, text='KF 1 Value (%) Default=0', font=('Arial', 8))
    value_kf_CH1.pack()

    value_box_kf_CH1 = tk.Entry(category_frame_inner_4B,font=('Arial', 8), width=15)
    value_box_kf_CH1.pack()  # Add padding as needed

    name_kf_CH2 = tk.Label(category_frame_inner_4A, text='KF 2 Name', font=('Arial', 8))
    name_kf_CH2.pack()

    name_box_kf_CH2 = tk.Entry(category_frame_inner_4A,font=('Arial', 8), width=15)
    name_box_kf_CH2.pack()  # Add padding as needed

    value_kf_CH2 = tk.Label(category_frame_inner_4B, text='KF 2 Value (%) Default=0', font=('Arial', 8))
    value_kf_CH2.pack()

    value_box_kf_CH2 = tk.Entry(category_frame_inner_4B,font=('Arial', 8), width=15)
    value_box_kf_CH2.pack()  # Add padding as needed

    name_kf_CH3 = tk.Label(category_frame_inner_4A, text='KF 3 Name', font=('Arial', 8))
    name_kf_CH3.pack()

    name_box_kf_CH3 = tk.Entry(category_frame_inner_4A,font=('Arial', 8), width=15)
    name_box_kf_CH3.pack()  # Add padding as needed

    value_kf_CH3 = tk.Label(category_frame_inner_4B, text='KF 3 Value (%) Default=0', font=('Arial', 8))
    value_kf_CH3.pack()

    value_box_kf_CH3 = tk.Entry(category_frame_inner_4B,font=('Arial', 8), width=15)
    value_box_kf_CH3.pack()  # Add padding as needed

    name_kf_CH4 = tk.Label(category_frame_inner_4A, text='KF 4 Name', font=('Arial', 8))
    name_kf_CH4.pack()

    name_box_kf_CH4 = tk.Entry(category_frame_inner_4A,font=('Arial', 8), width=15)
    name_box_kf_CH4.pack()  # Add padding as needed

    value_kf_CH4 = tk.Label(category_frame_inner_4B, text='KF 4 Value (%) Default=0', font=('Arial', 8))
    value_kf_CH4.pack()

    value_box_kf_CH4 = tk.Entry(category_frame_inner_4B,font=('Arial', 8), width=15)
    value_box_kf_CH4.pack()  # Add padding as needed

    name_kf_CH5 = tk.Label(category_frame_inner_4A, text='KF 5 Name', font=('Arial', 8))
    name_kf_CH5.pack()

    name_box_kf_CH5 = tk.Entry(category_frame_inner_4A,font=('Arial', 8), width=15)
    name_box_kf_CH5.pack()  # Add padding as needed

    value_kf_CH5 = tk.Label(category_frame_inner_4B, text='KF 5 Value (%) Default=0', font=('Arial', 8))
    value_kf_CH5.pack()

    value_box_kf_CH5 = tk.Entry(category_frame_inner_4B,font=('Arial', 8), width=15)
    value_box_kf_CH5.pack()  # Add padding as needed

    # Invoice Factors Caloriemeter Cold
    category_frame_inner_5 = tk.Frame(category_frame)
    category_frame_inner_5.pack(side='left',padx=5)  # Add padding as needed

    category_frame_inner_5A = tk.Frame(category_frame_inner_5)
    category_frame_inner_5A.pack(side='left')  # Add padding as needed

    category_frame_inner_5B = tk.Frame(category_frame_inner_5)
    category_frame_inner_5B.pack(side='left')  # Add padding as needed

    category_label_CCA = tk.Label(category_frame_inner_5A, text='Caloriemeter Cold', font=('Arial', 10, 'bold'))
    category_label_CCA.pack()

    category_label_CCB = tk.Label(category_frame_inner_5B, text='', font=('Arial', 10, 'bold'))
    category_label_CCB.pack()

    name_df_CC1 = tk.Label(category_frame_inner_5A, text='DF 1', font=('Arial', 8))
    name_df_CC1.pack()

    name_box_df_CC1 = tk.Entry(category_frame_inner_5A,font=('Arial', 8), width=15, bg="#D3D3D3")
    name_box_df_CC1.pack()  # Add padding as needed

    value_df_CC1 = tk.Label(category_frame_inner_5B, text='DF 1 Value', font=('Arial', 8))
    value_df_CC1.pack()

    value_box_df_CC1 = tk.Entry(category_frame_inner_5B,font=('Arial', 8), width=15, bg="#D3D3D3")
    value_box_df_CC1.pack()  # Add padding as needed

    name_df_CC2 = tk.Label(category_frame_inner_5A, text='DF 2 Name', font=('Arial', 8))
    name_df_CC2.pack()

    name_box_df_CC2 = tk.Entry(category_frame_inner_5A,font=('Arial', 8), width=15)
    name_box_df_CC2.pack()  # Add padding as needed

    value_df_CC2 = tk.Label(category_frame_inner_5B, text='DF 2 Value Default=1', font=('Arial', 8))
    value_df_CC2.pack()

    value_box_df_CC2 = tk.Entry(category_frame_inner_5B,font=('Arial', 8), width=15)
    value_box_df_CC2.pack()  # Add padding as needed

    blank_label_CC1A = tk.Label(category_frame_inner_5A, text="", font=('Arial', 8))
    blank_label_CC1A.pack()    

    blank_label_CC1B = tk.Label(category_frame_inner_5B, text="", font=('Arial', 8))
    blank_label_CC1B.pack()    

    name_kf_CC1 = tk.Label(category_frame_inner_5A, text='KF 1 Name', font=('Arial', 8))
    name_kf_CC1.pack()

    name_box_kf_CC1 = tk.Entry(category_frame_inner_5A,font=('Arial', 8), width=15)
    name_box_kf_CC1.pack()  # Add padding as needed

    value_kf_CC1 = tk.Label(category_frame_inner_5B, text='KF 1 Value (%) Default=0', font=('Arial', 8))
    value_kf_CC1.pack()

    value_box_kf_CC1 = tk.Entry(category_frame_inner_5B,font=('Arial', 8), width=15)
    value_box_kf_CC1.pack()  # Add padding as needed

    name_kf_CC2 = tk.Label(category_frame_inner_5A, text='KF 2 Name', font=('Arial', 8))
    name_kf_CC2.pack()

    name_box_kf_CC2 = tk.Entry(category_frame_inner_5A,font=('Arial', 8), width=15)
    name_box_kf_CC2.pack()  # Add padding as needed

    value_kf_CC2 = tk.Label(category_frame_inner_5B, text='KF 2 Value (%) Default=0', font=('Arial', 8))
    value_kf_CC2.pack()

    value_box_kf_CC2 = tk.Entry(category_frame_inner_5B,font=('Arial', 8), width=15)
    value_box_kf_CC2.pack()  # Add padding as needed

    name_kf_CC3 = tk.Label(category_frame_inner_5A, text='KF 3 Name', font=('Arial', 8))
    name_kf_CC3.pack()

    name_box_kf_CC3 = tk.Entry(category_frame_inner_5A,font=('Arial', 8), width=15)
    name_box_kf_CC3.pack()  # Add padding as needed

    value_kf_CC3 = tk.Label(category_frame_inner_5B, text='KF 3 Value (%) Default=0', font=('Arial', 8))
    value_kf_CC3.pack()

    value_box_kf_CC3 = tk.Entry(category_frame_inner_5B,font=('Arial', 8), width=15)
    value_box_kf_CC3.pack()  # Add padding as needed

    name_kf_CC4 = tk.Label(category_frame_inner_5A, text='KF 4 Name', font=('Arial', 8))
    name_kf_CC4.pack()

    name_box_kf_CC4 = tk.Entry(category_frame_inner_5A,font=('Arial', 8), width=15)
    name_box_kf_CC4.pack()  # Add padding as needed

    value_kf_CC4 = tk.Label(category_frame_inner_5B, text='KF 4 Value (%) Default=0', font=('Arial', 8))
    value_kf_CC4.pack()

    value_box_kf_CC4 = tk.Entry(category_frame_inner_5B,font=('Arial', 8), width=15)
    value_box_kf_CC4.pack()  # Add padding as needed

    name_kf_CC5 = tk.Label(category_frame_inner_5A, text='KF 5 Name', font=('Arial', 8))
    name_kf_CC5.pack()

    name_box_kf_CC5 = tk.Entry(category_frame_inner_5A,font=('Arial', 8), width=15)
    name_box_kf_CC5.pack()  # Add padding as needed

    value_kf_CC5 = tk.Label(category_frame_inner_5B, text='KF 5 Value (%) Default=0', font=('Arial', 8))
    value_kf_CC5.pack()

    value_box_kf_CC5 = tk.Entry(category_frame_inner_5B,font=('Arial', 8), width=15)
    value_box_kf_CC5.pack()  # Add padding as needed

    # Center the category_frame within the main window
    category_frame.pack_configure(anchor='center')
    
    #invoice buttons
    retrieve_button = tk.Button(button_frame, text='Retrieve Values from SQL', command=lambda: factors_from_sql(engine, session))
    retrieve_button.pack()

    store_button = tk.Button(button_frame, text='Post Values to SQL', command=lambda: factors_to_sql(engine, session))
    store_button.pack()



    # Main invoice entered measurements
    entered_measurements_frame = tk.Frame(tab2)
    entered_measurements_frame.pack()  # Add padding as needed

    # Entered Measurement - Water
    entered_measurement_frame_inner_W = tk.Frame(entered_measurements_frame)
    entered_measurement_frame_inner_W.pack(side='left')  # Add padding as needed

    measurement_label_W = tk.Label(entered_measurement_frame_inner_W, text='Water Usage (m³)', font=('Arial', 10, 'bold'))
    measurement_label_W.pack()

    measurement_W = tk.Entry(entered_measurement_frame_inner_W)
    measurement_W.pack()  # Add padding as needed

    # Entered Measurement - Electric
    entered_measurement_frame_inner_E = tk.Frame(entered_measurements_frame)
    entered_measurement_frame_inner_E.pack(side='left')  # Add padding as needed

    measurement_label_E = tk.Label(entered_measurement_frame_inner_E, text='Electric Usage (kW)', font=('Arial', 10, 'bold'))
    measurement_label_E.pack()

    measurement_E = tk.Entry(entered_measurement_frame_inner_E)
    measurement_E.pack()  # Add padding as needed

    # Entered Measurement - Gas
    entered_measurement_frame_inner_G = tk.Frame(entered_measurements_frame)
    entered_measurement_frame_inner_G.pack(side='left')  # Add padding as needed

    measurement_label_G = tk.Label(entered_measurement_frame_inner_G, text='Gas Usage (m³)', font=('Arial', 10, 'bold'))
    measurement_label_G.pack()

    measurement_G = tk.Entry(entered_measurement_frame_inner_G)
    measurement_G.pack()  # Add padding as needed

    # Entered Measurement - Caloriemeter Hot
    entered_measurement_frame_inner_CH = tk.Frame(entered_measurements_frame)
    entered_measurement_frame_inner_CH.pack(side='left')  # Add padding as needed

    measurement_label_CH = tk.Label(entered_measurement_frame_inner_CH, text='Caloriemeter Hot Usage (kcal)', font=('Arial', 10, 'bold'))
    measurement_label_CH.pack()

    measurement_CH = tk.Entry(entered_measurement_frame_inner_CH)
    measurement_CH.pack()  # Add padding as needed

    # Entered Measurement - Caloriemeter Cold
    entered_measurement_frame_inner_CC = tk.Frame(entered_measurements_frame)
    entered_measurement_frame_inner_CC.pack(side='left')  # Add padding as needed

    measurement_label_CC = tk.Label(entered_measurement_frame_inner_CC, text='Caloriemeter Cold Usage (kcal)', font=('Arial', 10, 'bold'))
    measurement_label_CC.pack()

    measurement_CC = tk.Entry(entered_measurement_frame_inner_CC)
    measurement_CC.pack()  # Add padding as needed

    # Money invoice entered 
    entered_measurements_frame2 = tk.Frame(tab2)
    entered_measurements_frame2.pack()  # Add padding as needed

    # Entered Measurement - Water
    entered_measurement_frame_inner_W2 = tk.Frame(entered_measurements_frame2)
    entered_measurement_frame_inner_W2.pack(side='left')  # Add padding as needed

    measurement_label_W2 = tk.Label(entered_measurement_frame_inner_W2, text='Water Unit Cost', font=('Arial', 10, 'bold'))
    measurement_label_W2.pack()

    measurement_W2 = tk.Entry(entered_measurement_frame_inner_W2)
    measurement_W2.pack()  # Add padding as needed

    # Entered Measurement - Electric
    entered_measurement_frame_inner_E2 = tk.Frame(entered_measurements_frame2)
    entered_measurement_frame_inner_E2.pack(side='left')  # Add padding as needed

    measurement_label_E2 = tk.Label(entered_measurement_frame_inner_E2, text='Electric Unit Cost', font=('Arial', 10, 'bold'))
    measurement_label_E2.pack()

    measurement_E2 = tk.Entry(entered_measurement_frame_inner_E2)
    measurement_E2.pack()  # Add padding as needed

    # Entered Measurement - Gas
    entered_measurement_frame_inner_G2 = tk.Frame(entered_measurements_frame2)
    entered_measurement_frame_inner_G2.pack(side='left')  # Add padding as needed

    measurement_label_G2 = tk.Label(entered_measurement_frame_inner_G2, text='Gas Unit Cost', font=('Arial', 10, 'bold'))
    measurement_label_G2.pack()

    measurement_G2 = tk.Entry(entered_measurement_frame_inner_G2)
    measurement_G2.pack()  # Add padding as needed

    # Entered Measurement - Caloriemeter Hot
    entered_measurement_frame_inner_CH2 = tk.Frame(entered_measurements_frame2)
    entered_measurement_frame_inner_CH2.pack(side='left')  # Add padding as needed

    measurement_label_CH2 = tk.Label(entered_measurement_frame_inner_CH2, text='Caloriemeter Hot Unit Cost', font=('Arial', 10, 'bold'))
    measurement_label_CH2.pack()

    measurement_CH2 = tk.Entry(entered_measurement_frame_inner_CH2)
    measurement_CH2.pack()  # Add padding as needed

    # Entered Measurement - Caloriemeter Cold
    entered_measurement_frame_inner_CC2 = tk.Frame(entered_measurements_frame2)
    entered_measurement_frame_inner_CC2.pack(side='left')  # Add padding as needed

    measurement_label_CC2 = tk.Label(entered_measurement_frame_inner_CC2, text='Caloriemeter Cold Unit Cost', font=('Arial', 10, 'bold'))
    measurement_label_CC2.pack()

    measurement_CC2 = tk.Entry(entered_measurement_frame_inner_CC2)
    measurement_CC2.pack()  # Add padding as needed

    button_frame2 = tk.Frame(tab2)
    button_frame2.pack(pady=10)

    #invoice cost usage enter buttons
    retrieve_button = tk.Button(button_frame2, text='Retrieve Usage from SQL', command=lambda: invoice_usage_from_sql(engine, session))
    retrieve_button.pack()

    store_button = tk.Button(button_frame2, text='Post Usage to SQL', command=lambda: invoice_usage_to_sql(engine, session))
    store_button.pack()


    #invoice creation buttons -print
    invoice_table_frame = tk.Frame(tab3)
    invoice_table_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=False)


    invoice_table = ttk.Treeview(invoice_table_frame, columns=("Counter ID", "First Reading Date", "Last Reading Date", "Reading", "Category", "Customer", "Calculated Total Reading", "Adjusted Reading", "Invoice Total Usage", "DF1", "DF2 Result", "DF3","DF3 Result","KF1 Result", "KF2 Result", "KF3 Result", "KF4 Result", "KF5 Result", "KF Total Result","Grand Total"))
    invoice_table.heading("Counter ID", text="Counter ID")
    invoice_table.heading("First Reading Date", text="First Reading Date")
    invoice_table.heading("Last Reading Date", text="Last Reading Date")
    invoice_table.heading("Reading", text="Reading")
    invoice_table.heading("Category", text="Category")
    invoice_table.heading("Customer", text="Customer")
    invoice_table.heading("Calculated Total Reading", text="Calculated Total Reading")
    invoice_table.heading("Adjusted Reading", text="Adjusted Reading")
    invoice_table.heading("Invoice Total Usage", text="Invoice Total Usage")
    invoice_table.heading("DF1", text="DF1")
    invoice_table.heading("DF2 Result", text="DF2 Result")
    invoice_table.heading("DF3", text="DF3")
    invoice_table.heading("DF3 Result", text="DF3 Result")
    invoice_table.heading("KF1 Result", text="KF1 Result")
    invoice_table.heading("KF2 Result", text="KF2 Result")
    invoice_table.heading("KF3 Result", text="KF3 Result")
    invoice_table.heading("KF4 Result", text="KF4 Result")
    invoice_table.heading("KF5 Result", text="KF5 Result")
    invoice_table.heading("KF Total Result", text="KF Total Result")
    invoice_table.heading("Grand Total", text="Grand Total")
    invoice_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True,pady=10)
    # Configure column anchors to center the information
    invoice_table.column("Counter ID", anchor="center")
    invoice_table.column("First Reading Date", anchor="center")
    invoice_table.column("Last Reading Date", anchor="center")
    invoice_table.column("Reading", anchor="center")
    invoice_table.column("Category", anchor="center")
    invoice_table.column("Customer", anchor="center")
    invoice_table.column("Calculated Total Reading", anchor="center")
    invoice_table.column("Adjusted Reading", anchor="center")
    invoice_table.column("Invoice Total Usage", anchor="center")
    invoice_table.column("DF1", anchor="center")
    invoice_table.column("DF2 Result", anchor="center")
    invoice_table.column("DF3", anchor="center")
    invoice_table.column("DF3 Result", anchor="center")
    invoice_table.column("KF1 Result", anchor="center")
    invoice_table.column("KF2 Result", anchor="center")
    invoice_table.column("KF3 Result", anchor="center")
    invoice_table.column("KF4 Result", anchor="center")
    invoice_table.column("KF5 Result", anchor="center")
    invoice_table.column("KF Total Result", anchor="center")
    invoice_table.column("Grand Total", anchor="center")
    invoice_table.column("#0", width = 0, stretch = "no")




    invoice_table_column_widths = {
        "Counter ID": 60,
        "First Reading Date": 80,
        "Last Reading Date":80,
        "Reading":60,
        "Category": 60,
        "Customer": 60,
        "Calculated Total Reading": 60,
        "Adjusted Reading": 60,
        "Invoice Total Usage": 60,
        "DF1": 60,
        "DF2 Result": 60,
        "DF3":60,
        "DF3 Result": 60,
        "KF1 Result": 60,
        "KF2 Result": 60,
        "KF3 Result": 60,
        "KF4 Result": 60,
        "KF5 Result": 60,
        "KF Total Result": 60,
        "Grand Total": 60
    }
    # Update the column widths in the olcum_table widget
    for column, width in invoice_table_column_widths.items():
        invoice_table.column(column, width=width)

    invoice_scrollbar = ttk.Scrollbar(invoice_table_frame, orient=tk.VERTICAL, command=invoice_table.yview)
    invoice_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    invoice_table.configure(yscrollcommand=invoice_scrollbar.set)

    update_dropdown_assignment = tk.Button(tab3, text="Update Dropdown List", command=refresh_dropdown_assignment_data)
    update_dropdown_assignment.pack(pady=2)

    assignment_label = ttk.Label(tab3, text="Select Assignment:")
    assignment_label.pack(pady=2)
    unique_assignments =[]
    assignment_dropdown = ttk.Combobox(tab3, values=unique_assignments)
    assignment_dropdown.pack(pady=2)
    assignment_dropdown.bind("<<ComboboxSelected>>", assignment_dropdown_selected)

    fatura_type_dropdown = ttk.Combobox(tab3, values=["Electric", "Water", "Gas", "Caloriemeter Hot", "Caloriemeter Cold"])
    fatura_type_dropdown.set("Select an Invoice Type")  # Set the default text displayed
    fatura_type_dropdown.pack(pady=2)
    fatura_type_dropdown.bind("<<ComboboxSelected>>", fatura_type_dropdown_selected)

    currency_dropdown = ttk.Combobox(tab3, values=["USD", "EUR", "JPY", "GBP", "CHF","CNY","AZN","CAD","RUB"])
    currency_dropdown.set("Select a Currency")  # Set the default text displayed
    currency_dropdown.pack(pady=2)
    currency_dropdown.bind("<<ComboboxSelected>>", currency_dropdown_selected)

    customer_date_button_frame = tk.Frame(tab3)
    customer_date_button_frame.pack()  # Add padding as needed

    customer_date_button_frameA = tk.Frame(customer_date_button_frame)
    customer_date_button_frameA.pack(side='left')  # Add padding as needed

    customer_date_button_frameB = tk.Frame(customer_date_button_frame)
    customer_date_button_frameB.pack(side='left')  # Add padding as needed

    # Start Date
    start_date_button = tk.Button(customer_date_button_frameA, text="Select Start Date", command=lambda: open_start_date_picker(start_date_text))
    start_date_button.pack(pady=2)

    start_date_text = tk.Text(customer_date_button_frameA, height=1, width=12)
    start_date_text.pack(pady=2)

    # End Date
    end_date_button = tk.Button(customer_date_button_frameB, text="Select End Date", command=lambda: open_end_date_picker(end_date_text))
    end_date_button.pack(pady=2)

    end_date_text = tk.Text(customer_date_button_frameB, height=1, width=12)
    end_date_text.pack(pady=2)

    prepare_invoice_button = tk.Button(tab3, text='Prepare Invoice', command=lambda: customer_data_prep(engine, session))
    prepare_invoice_button.pack()

    print_button = tk.Button(tab3, text='Print', command= customer_data_print)
    print_button.pack()

    #tab 4 print data for all of the project
    
    date_button_frame = tk.Frame(tab4)
    date_button_frame.pack()  # Add padding as needed

    date_button_frameA = tk.Frame(date_button_frame)
    date_button_frameA.pack(side='left')  # Add padding as needed

    date_button_frameB = tk.Frame(date_button_frame)
    date_button_frameB.pack(side='left')  # Add padding as needed

    # All Data Start Date
    all_data_start_date_button = tk.Button(date_button_frameA, text="Select Start Date", command=lambda: all_data_open_start_date_picker(all_data_start_date_text))
    all_data_start_date_button.pack(pady=2)

    all_data_start_date_text = tk.Text(date_button_frameA, height=1, width=12)
    all_data_start_date_text.pack(pady=2)

    # All Data End Date
    all_data_end_date_button = tk.Button(date_button_frameB, text="Select End Date", command=lambda: all_data_open_end_date_picker(all_data_end_date_text))
    all_data_end_date_button.pack(pady=2)

    all_data_end_date_text = tk.Text(date_button_frameB, height=1, width=12)
    all_data_end_date_text.pack(pady=2)

    prepare_all_data_button = tk.Button(tab4, text='Prepare All Data', command= all_data_prep)
    prepare_all_data_button.pack(pady=2)

    print_all_data_button = tk.Button(tab4, text='Print', command= all_data_print)
    print_all_data_button.pack()


    mainwindow.mainloop()



# Create the login window
loginwindow = tk.Tk()
loginwindow.title("SBC Invoice Program")
loginwindow.geometry("400x300")  # Set initial size of the login window


# Create a blank spacer to position the first image slightly lower
blank_spacer = tk.Label(loginwindow, text="", height=1)
blank_spacer.pack()

# Get the directory where the script or executable is located
if getattr(sys, 'frozen', False):
    # Executable mode
    script_dir = os.path.dirname(sys.executable)
else:
    # Script mode
    script_dir = os.path.dirname(os.path.abspath(__file__))

# Construct file paths for the images based on the script or executable location
global icon_path
global image_path
icon_path = os.path.join(script_dir, "Sauter_icon.jpg")
image_path = os.path.join(script_dir, "Sauter_logo.png")

# Load the icon image
try:
    icon = Image.open(icon_path)
    loginwindow.iconphoto(True, ImageTk.PhotoImage(icon))
except Exception as e:
    pass

# Create a blank spacer to position the first image slightly lower
blank_spacer = Label(loginwindow, text="", height=1)
blank_spacer.pack()

# Load the logo image
try:
    image = Image.open(image_path)
    tk_image = ImageTk.PhotoImage(image)

    # Create a Tkinter label to display the image
    image_label = Label(loginwindow, image=tk_image)
    image_label.pack()
except Exception as e:
    pass

#blank before the image logo
blank_login_label = tk.Label(loginwindow, text="")
blank_login_label.pack() 


# Create username label and entry
username_label = Label(loginwindow, text="Username:")
username_label.pack()
username_entry = Entry(loginwindow)
username_entry.pack()

# Create password label and entry
password_label = Label(loginwindow, text="Password:")
password_label.pack()
password_entry = Entry(loginwindow, show="*")
password_entry.pack()

# Create login button
login_button = Button(loginwindow, text="Login", command=login)
login_button.pack(pady=10)

# Create project label & version label

global project_name
project_name = "Port Baku Tower"

# Create the label with the formatted text
project_label = Label(loginwindow, text=f"Project: {project_name}")
project_label.pack()

version_label = Label(loginwindow, text="Version: 1.0")
version_label.pack()


# Start the main loop
loginwindow.mainloop()