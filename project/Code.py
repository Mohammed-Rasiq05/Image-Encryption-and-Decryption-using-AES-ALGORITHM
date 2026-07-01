import tkinter as tk
from tkinter import filedialog, messagebox
import cv2
import numpy as np
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
import hashlib
from PIL import Image, ImageTk
import os
import random
import struct

# Global variables
file_path = None
binary_chars = []

def derive_key(password):
    """Derives a 32-byte key from a password using SHA-256"""
    return hashlib.sha256(password.encode()).digest()

def encrypt_image():
    global file_path
    if not file_path:
        messagebox.showerror("Error", "Please select an image first!")
        return
    
    password = password_entry.get()
    if not password:
        messagebox.showerror("Error", "Please enter a password!")
        return

    key = derive_key(password)
    
    image = cv2.imread(file_path)
    if image is None:
        messagebox.showerror("Error", "Could not open image!")
        return
    
    height, width, channels = image.shape
    image_data = image.tobytes()
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    encrypted_data = iv + cipher.encrypt(pad(image_data, AES.block_size))
    
    save_path = filedialog.asksaveasfilename(defaultextension=".bin", filetypes=[["Encrypted Files", "*.bin"]])
    if save_path:
        with open(save_path, "wb") as f:
            f.write(struct.pack("III", height, width, channels))  # Store dimensions
            f.write(encrypted_data)
        messagebox.showinfo("Success", "Image Encrypted and Saved!")

def decrypt_image():
    global file_path
    if not file_path:
        messagebox.showerror("Error", "Please select an encrypted file first!")
        return
    
    password = password_entry.get()
    if not password:
        messagebox.showerror("Error", "Please enter a password!")
        return

    key = derive_key(password)
    
    try:
        with open(file_path, "rb") as f:
            height, width, channels = struct.unpack("III", f.read(12))  # Read dimensions
            encrypted_data = f.read()
        
        iv = encrypted_data[:16]
        cipher = AES.new(key, AES.MODE_CBC, iv)
        decrypted_data = unpad(cipher.decrypt(encrypted_data[16:]), AES.block_size)

        decrypted_image = np.frombuffer(decrypted_data, dtype=np.uint8).reshape((height, width, channels))

        save_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[["PNG Files", "*.png"]])
        if save_path:
            cv2.imwrite(save_path, decrypted_image)
            messagebox.showinfo("Success", "Image Decrypted and Saved!")

    except Exception as e:
        messagebox.showerror("Error", f"Decryption failed: {e}")

def select_image():
    global file_path
    file_path = filedialog.askopenfilename(filetypes=[["Image Files", "*.jpg;*.png"]])
    if not file_path:
        return
    file_path_label.config(text=f"Selected File: {os.path.basename(file_path)}")
    display_preview(file_path)

def select_encrypted_file():
    global file_path
    file_path = filedialog.askopenfilename(filetypes=[["Encrypted Files", "*.bin"]])
    if not file_path:
        return
    file_path_label.config(text=f"Selected Encrypted File: {os.path.basename(file_path)}")

def display_preview(image_path):
    image = Image.open(image_path)
    image.thumbnail((150, 150))
    img = ImageTk.PhotoImage(image)
    preview_label.config(image=img)
    preview_label.image = img

def move_binary():
    """Moves the binary digits down the screen."""
    for label, speed in binary_chars:
        x, y = canvas.coords(label)
        if y > 550:  # Reset to top if it reaches the bottom
            new_x = random.randint(10, 590)
            canvas.coords(label, new_x, -50)
        else:
            canvas.move(label, 0, speed)
    root.after(50, move_binary)

# Tkinter Root
root = tk.Tk()
root.title("Image Encryption & Decryption")
root.geometry("600x550")
root.resizable(False, False)
root.configure(bg="#1E1E1E")

# Background Canvas (Binary Rain Effect)
canvas = tk.Canvas(root, width=600, height=550, bg="#1E1E1E", highlightthickness=0)
canvas.place(x=0, y=0, relwidth=1, relheight=1)

# Generate More Falling Binary Numbers
for _ in range(100):  
    x = random.randint(10, 590)
    y = random.randint(-550, 0)
    speed = random.randint(2, 6)
    digit = random.choice(["0", "1"])
    label = canvas.create_text(x, y, text=digit, font=("Courier", 18, "bold"), fill="#00FF00")
    binary_chars.append((label, speed))

move_binary()  # Start animation

# Foreground UI Frame
ui_frame = tk.Frame(root, bg="#1E1E1E")
ui_frame.place(relx=0.5, rely=0.5, anchor="center")

custom_font = ("Helvetica", 12)

title_label = tk.Label(ui_frame, text="🔒 Image Encryption & Decryption 🔒", font=("Helvetica", 18, "bold"), fg="#00FF00", bg="#1E1E1E")
title_label.pack(pady=10)

file_path_label = tk.Label(ui_frame, text="No file selected", font=custom_font, fg="#FFFFFF", bg="#1E1E1E")
file_path_label.pack(pady=5)

preview_label = tk.Label(ui_frame, bg="#1E1E1E")
preview_label.pack(pady=5)

password_frame = tk.Frame(ui_frame, bg="#1E1E1E")
password_frame.pack(pady=10)

tk.Label(password_frame, text="Password:", font=custom_font, fg="#FFFFFF", bg="#1E1E1E").grid(row=0, column=0, padx=10)
password_entry = tk.Entry(password_frame, show="*", width=30, font=custom_font, bd=2)
password_entry.grid(row=0, column=1, padx=10)

button_frame = tk.Frame(ui_frame, bg="#1E1E1E")
button_frame.pack(pady=10)

select_button = tk.Button(button_frame, text="Select Image To Encrypt", command=select_image, font=custom_font, bg="#00BFFF", fg="white", relief="flat", padx=10, pady=5)
select_button.grid(row=0, column=0, padx=10)

select_encrypted_button = tk.Button(button_frame, text="Select Image To Decrypt", command=select_encrypted_file, font=custom_font, bg="#FF9800", fg="white", relief="flat", padx=10, pady=5)
select_encrypted_button.grid(row=0, column=1, padx=10)

encrypt_button = tk.Button(ui_frame, text="Encrypt Image", command=encrypt_image, font=custom_font, bg="#28A745", fg="white", relief="flat", padx=10, pady=5)
encrypt_button.pack(pady=5)

decrypt_button = tk.Button(ui_frame, text="Decrypt Image", command=decrypt_image, font=custom_font, bg="#DC3545", fg="white", relief="flat", padx=10, pady=5)
decrypt_button.pack(pady=5)

root.mainloop()
