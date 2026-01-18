import csv #for reading and writing CSV files.
import os #to check if file exists or not.
from cryptography.fernet import Fernet #Fernet is used for encryption and decryption.
import tkinter as tk
from tkinter import messagebox
#import getpass to securely get user input for passwords without showing it on screen for security purposes. 


# ------------------ Encryption Setup -----------------------

def load_key():
    if os.path.exists("secret.key"): #returns true if the file exists 
        with open("secret.key" , "rb") as key_file: #if key exists open in binary mode and read it. 
            key = key_file.read()
    else:
        key = Fernet.generate_key() #if the key does not exist generate a new key named as secret.key
        with open("secret.key", "wb") as key_file: 
            key_file.write(key)
    return key

key = load_key()
fernet = Fernet(key) #creates a fernet object to encrypt and decrypt passwords. 

CSV_FILE = "passwords.csv" #name of csv storage file 


# ------------------ HELPER FUNCTIONS -----------------------

def add_password():
    website = website_entry.get()
    username = username_entry.get()
    password = password_entry.get()
    print(f"Added: {website}, {username}, {password}")

    if not website or not username or not password:
        messagebox.showwarning("Input Error", "All fields are required!")
        return

    encrypted_password = fernet.encrypt(password.encode()).decode() #encrypt the password and decode it to string format.

    file_exists = os.path.exists(CSV_FILE) #check if csv file already exists 
    with open(CSV_FILE , 'a' , newline = '') as file: #open csv file in append mode 
        writer = csv.writer(file) #prepare csv writer object 
        if not file_exists:
            writer.writerow(["website" , "username" , "password"]) #write header if file does not exist
        writer.writerow([website , username , encrypted_password]) #write the website, username and encrypted password to the csv file.
    
    messagebox.showinfo("Success", f"Password for {website} added successfully!")
    clear_entries()



def get_password():
    website = website_entry.get()
    print(f"Get password for {website}")

    if not os.path.exists(CSV_FILE):
        messagebox.showwarning("No Data", "No passwords has been stored yet.")
        return 
    
    with open(CSV_FILE , 'r') as file:
        reader = csv.DictReader(file) #read csv rows as dictionaries 
        for row in reader:
            if row['website'].lower() == website.lower():
                decrypted_pass = fernet.decrypt(row['password'].encode()).decode() #decrypt the password
                messagebox.showinfo("Password Retrieved", f"Username: {row['username']}\nPassword: {decrypted_pass}")
                return
    messagebox.showwarning("Not Found", f"No password found for {website}.")



def update_password():
    website = website_entry.get()
    print(f"Updated password for {website}")

    if not os.path.exists(CSV_FILE):
        messagebox.showwarning("No Data", "No passwords has been stored yet.")
        return 

    updated = False
    rows = []

    #reads all existing passwords below 
    for row in csv.DictReader(open(CSV_FILE)):
            if row['website'].lower() == website.lower():
                new_password = password_entry.get()
                if not new_password:
                    messagebox.showwarning("Input Error", "Please enter a new password to update.")
                    return
                row['password'] = fernet.encrypt(new_password.encode()).decode() #encrypt the new password
                updated = True
            rows.append(row)

        #writes back all rows to the csv file
    if updated: 
        with open(CSV_FILE , 'w' , newline='') as file:
            fieldnames = ['website', 'username', 'password']
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        messagebox.showinfo("Success", f"Password for {website} updated successfully!")

    else:
        messagebox.showwarning("Not Found", f"No password found for {website}.")
        clear_entries()



def delete_password():
    website = website_entry.get()
    print(f"Deleted password for {website}")

    if not os.path.exists(CSV_FILE):
        messagebox.showwarning("No Data", "No passwords has been stored yet.")
        return 

    deleted = False
    rows = []

    #reads all existing passwords below 
    for row in csv.DictReader(open(CSV_FILE)):
            if row['website'].lower() == website.lower():
                deleted = True
                continue
            rows.append(row)

        #writes back remaining rows 
    if deleted: 
        with open(CSV_FILE , 'w' , newline='') as file:
            fieldnames = ['website', 'username', 'password']
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        
            messagebox.showinfo("Success", f"Password for {website} deleted successfully!")
    else:
            messagebox.showwarning("Not Found", f"No password found for {website}.")
            clear_entries()



def clear_entries():
    website_entry.delete(0, tk.END)
    username_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)



# ------------------ Tkinter GUI -----------------------

root = tk.Tk()
root.title("Password Manager")
root.configure(bg="#e6f7ff")
root.geometry("500x400")
root.resizable(False, False)

#Center the window 
def center_window(root, width = 500, height = 400):
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')

center_window(root)

# Fonts
font_label = ("Times New Roman", 12)
font_entry = ("Times New Roman", 12)
font_button = ("Times New Roman", 11, "bold")
font_title = ("Times New Roman", 16, "bold")

# Title
title = tk.Label(root, text="Secure Password Manager", font=font_title, bg="#e6f7ff")
title.grid(row=0, column=0, columnspan=2, pady=15)


# Labels and Entries
tk.Label(root, text="Website:", font=font_label, bg="#e6f7ff").grid(row=1, column=0, padx=10, pady=5, sticky="w")
website_entry = tk.Entry(root, width=30, font=font_entry)
website_entry.grid(row=1, column=1, padx=10, pady=5)

tk.Label(root, text="Username/Email:", font=font_label, bg="#e6f7ff").grid(row=2, column=0, padx=10, pady=5, sticky="w")
username_entry = tk.Entry(root, width=30, font=font_entry)
username_entry.grid(row=2, column=1, padx=10, pady=5)

tk.Label(root, text="Password:", font=font_label, bg="#e6f7ff").grid(row=3, column=0, padx=10, pady=5, sticky="w")
password_entry = tk.Entry(root, width=30, font=font_entry, show='*')
password_entry.grid(row=3, column=1, padx=10, pady=5)

# Buttons
tk.Button(root, text="Add Password", width=15, font=font_button, bg="#4CAF50", fg="white", command=add_password).grid(row=4, column=0, padx=10, pady=10)
tk.Button(root, text="Get Password", width=15, font=font_button, bg="#2196F3", fg="white", command=get_password).grid(row=4, column=1, padx=10, pady=10)
tk.Button(root, text="Update Password", width=15, font=font_button, bg="#FF9800", fg="white", command=update_password).grid(row=5, column=0, padx=10, pady=5)
tk.Button(root, text="Delete Password", width=15, font=font_button, bg="#F44336", fg="white", command=delete_password).grid(row=5, column=1, padx=10, pady=5)


root.mainloop()