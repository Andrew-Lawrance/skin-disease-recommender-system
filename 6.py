import os
import tempfile
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext,Menu
from PIL import Image, ImageTk
import oracledb
import difflib
import webbrowser

oracledb.init_oracle_client(lib_dir=r"C:\oraclexe\instantclient_23_9")
ORACLE_USER = "system"
ORACLE_PASSWORD = "system"
ORACLE_DSN = "localhost:1521/XE" 
conn= oracledb.connect(user=ORACLE_USER, password=ORACLE_PASSWORD, dsn=ORACLE_DSN)

THEME_BG = "#fff1f5"
PANEL_BG = "#ffeef6"
ACCENT_PINK = "#ff6f91"
ACCENT_DEEP = "#c43b71"
TEXT_COLOR = "#2b2b2b"
FONT_FAMILY = "Segoe UI"

def big_font(size=14, weight="normal"):
    return (FONT_FAMILY, size, weight)

def call_refcursor(proc_name, params=()):
    cur = conn.cursor()
    refcur = cur.var(oracledb.CURSOR)
    try:
        args = list(params) + [refcur]
        cur.callproc(proc_name, args)
        rc = refcur.getvalue()
        rows = rc.fetchall()
        rc.close()
        return rows
    finally:
        cur.close()
        
def call_proc_with_flag(proc_name, params=()):
    cur = conn.cursor()
    try:
        out_flag = cur.var(int)
        args = list(params) + [out_flag]
        cur.callproc(proc_name, args)
        return out_flag.getvalue()
    finally:
        cur.close()
        
def call_function(func_name, return_type, params=()):
    cur = conn.cursor()
    try:
        return cur.callfunc(func_name, return_type, params)
    finally:
        cur.close()
        
THEME_BG = "#fff1f5"     
PANEL_BG = "#ffeef6"    
ACCENT_PINK = "#ff6f91"  
ACCENT_DEEP = "#c43b71"   
TEXT_COLOR = "#2b2b2b"
FONT_FAMILY = "Segoe UI"  

symptom_checkboxes = {}
symptom_vars = {}
current_role = None
current_user_name = None
s_checkboxes = {}
s_vars = {}

def get_all_symptoms():
    c = conn.cursor()
    c.execute("SELECT name FROM symptom")
    data = c.fetchall()
    symptoms_set = set()
    for row in data:
        for symptom in row[0].split(','):
            symptoms_set.add(symptom.strip())
    return sorted(list(symptoms_set))

def get_all_diseases():
    diseases = []
    cur = None
    try:
        cur = conn.cursor()
        cur.execute("SELECT name FROM Disease ORDER BY name") 
        rows = cur.fetchall()
        for row in rows:
            diseases.append(row[0])
            
    except oracledb.Error as err:
        messagebox.showerror("Database Error", f"Failed to get disease list: {err}")
        
    finally:
        if cur:
            cur.close()
            
    return sorted(list(diseases))
    

def log_disease_action(name, action):
    c = conn.cursor()
    try:
        c.execute("INSERT INTO disease_logs (disease_name, action) VALUES (:1, :2)", [name, action])
        conn.commit()
    except oracledb.Error as err:  
        messagebox.showerror("Error", f"Oracle Error: {err}")
    
    finally:
        c.close()
        
def who_url():
    webbrowser.open("https://apps.who.int/gb/ebwha/pdf_files/WHA78/A78_R15-en.pdf")
    
def open_url_instagram():
    try:
        messagebox.showinfo('INSTAGRAM', 'Opening Instagram...')
        webbrowser.open("https://www.instagram.com/indianskinblog/?hl=en")
    except Exception:
        pass

def open_url1():
    webbrowser.open("https://www.mayoclinic.org/diseases-conditions/cancer/symptoms-causes/syc-20370588")

def open_url2():
    webbrowser.open("https://www.facebook.com")

def open_url3():
    webbrowser.open("https://x.com/_skin_care")

def open_url4():
    webbrowser.open("https://t.me/s/skincareaz?before=9")

def open_url5():
    webbrowser.open("https://www.youtube.com/results?search_query=skin+disease")

root = tk.Tk()
root.title("Skin Disease Treatment Recommender")
root.state("zoomed")

menu = Menu(root)
root.config(menu=menu)

helpmenu = Menu(menu, tearoff=0)
menu.add_cascade(label='Help', menu=helpmenu)
helpmenu.add_command(label='About', command=lambda: messagebox.showinfo(
    "About", "Skin Disease Recommender\n2025 - Smart Health System\nMINI PROJECT \n      by\nLAWRENCE \nSANTHOSH \nPONVEL "))

social = Menu(menu, tearoff=0)
menu.add_cascade(label='Social Media', menu=social)
social.add_command(label='Instagram', command=open_url_instagram)
social.add_command(label='Facebook', command=open_url2)
social.add_command(label='Twitter X', command=open_url3)
social.add_command(label='Telegram', command=open_url4)
social.add_command(label='Youtube', command=open_url5)

others = Menu(menu, tearoff=0)
menu.add_cascade(label='Others', menu=others)
others.add_command(label='Skin Cancer Symptoms', command=open_url1)

filemenu = Menu(menu, tearoff=0)
menu.add_cascade(label='Exit', menu=filemenu)
filemenu.add_command(label='Click to Exit', command=root.quit)

bg_canvas = tk.Canvas(root, highlightthickness=0, bg="#fff6fb")
bg_canvas.pack(fill="both", expand=True)

main_container = tk.Frame(bg_canvas, bg="#fff6fb")
main_container.place(relwidth=1, relheight=1)

TEMP_DIR = os.path.join(tempfile.gettempdir(), "skin_recommender_imgs")
os.makedirs(TEMP_DIR, exist_ok=True)

def big_font(size=14, weight="normal"):
    return (FONT_FAMILY, size, weight)

def create_fancy_button(parent, text, command, width=28, height=2, icon=None):
    frame = tk.Frame(parent, bg=THEME_BG)
    btn_text = f"{icon+'  ' if icon else ''}{text}"
    btn = tk.Button(frame, text=btn_text,
                    bg=ACCENT_PINK, fg="white",
                    font=big_font(16, "bold"),
                    width=width, height=height,
                    bd=0, relief="flat",
                    activebackground=ACCENT_DEEP,
                    cursor="hand2",
                    command=command)
    btn.pack(fill="both", expand=True, padx=2, pady=2)
    return frame, btn

def open_log_window():  
    def view_logs():
        logs_text.config(state='normal')
        logs_text.delete('1.0', tk.END)
        cur = None
        try:
            cur = conn.cursor()
            log_cursor = cur.var(oracledb.CURSOR)
            cur.callproc('get_admin_logs', [log_cursor])
            rows = log_cursor.getvalue().fetchall()

            if not rows:
                logs_text.insert(tk.END, "No admin logs found.")
                return

            for r in rows:
                log_id, username, disease, action, time, details = r
                logs_text.insert(tk.END, f"ID: {log_id}\n")
                logs_text.insert(tk.END, f"  User:   {username}\n")
                logs_text.insert(tk.END, f"  Action: {action}\n")
                logs_text.insert(tk.END, f"  Time:   {time}\n")
                logs_text.insert(tk.END, f"  Target: {disease}\n")
                logs_text.insert(tk.END, f"  Details: {details}\n")
                logs_text.insert(tk.END, f"{'-'*80}\n")
            
        except oracledb.Error as err:
            messagebox.showerror("Database Error", f"Failed to get logs: {err}")
            win.lift()
        finally:
            if cur:
                cur.close()
            logs_text.config(state='disabled')

    win = tk.Toplevel(root)
    win.title("Admin Audit Logs")
    win.state("zoomed")
    win.geometry("900x520")
    win.config(bg=PANEL_BG)
    
    left = tk.Frame(win, bg=PANEL_BG, width=520)
    left.pack(side="left", fill="both", expand=False, padx=12, pady=12)
    right = tk.Frame(win, bg=PANEL_BG)
    right.pack(side="right", fill="both", expand=True, padx=12, pady=12)
    
    hdr = tk.Label(left, text="Admin Audit Logs", font=big_font(20,"bold"), bg=PANEL_BG, fg=TEXT_COLOR)
    hdr.pack(anchor="w", padx=16, pady=(12,6))
    
    try:
        log_image = Image.open('download (4).jpg')  # Use your image file
        log_image.thumbnail((400, 480))
        log_photo = ImageTk.PhotoImage(log_image)
        log_img_label = tk.Label(right, image=log_photo, bg=PANEL_BG, borderwidth=2, relief="solid")
        log_img_label.image = log_photo
        log_img_label.pack(pady=(5, 10))
    except Exception as e:
        print(f"Image not found: {e}")

    tk.Button(left, text="Refresh Logs", command=view_logs, bg=ACCENT_PINK, fg="white",
              font=big_font(14,"bold"), bd=0, activebackground=ACCENT_DEEP).pack(pady=6)
    logs_text = scrolledtext.ScrolledText(left, width=120, height=22, font=big_font(13), wrap="word")
    logs_text.pack(padx=12, pady=8, fill="both", expand=True)
    logs_text.config(state='disabled')
    view_logs()
open_disease_windows = []

def register_disease_window(window, refresh_callback):
    open_disease_windows.append({'window': window, 'refresh': refresh_callback})
    def on_close():
        try:
            open_disease_windows.remove({'window': window, 'refresh': refresh_callback})
        except:
            pass
        window.destroy()
    window.protocol("WM_DELETE_WINDOW", on_close)

def refresh_all_disease_windows():
    for item in open_disease_windows[:]:  # Use slice to avoid modification during iteration
        try:
            if item['window'].winfo_exists():
                item['refresh']()
            else:
                open_disease_windows.remove(item)
        except:
            try:
                open_disease_windows.remove(item)
            except:
                pass
            
def open_add_window():
    win = tk.Toplevel(root)
    win.title("Add Disease")
    win.geometry("900x1160")
    win.config(bg=PANEL_BG)
    
    def refresh_diseases_list():
        for widget in disease_list_frame.winfo_children():
            widget.destroy()
        diseases = get_all_diseases()
        if not diseases:
            tk.Label(disease_list_frame, text="No diseases in database yet.", 
                    font=big_font(12, "italic"), bg=PANEL_BG, fg="#999").pack(anchor="w", pady=10, padx=6)
        else:
            for i, disease in enumerate(diseases, 1):
                disease_frame = tk.Frame(disease_list_frame, bg="#fff", relief="solid", bd=1)
                disease_frame.pack(anchor="w", pady=3, padx=6, fill="x")
                tk.Label(disease_frame, text=f"{i}. {disease.capitalize()}", 
                        font=big_font(12), bg="#fff", fg=TEXT_COLOR,
                        anchor="w", padx=10, pady=5).pack(fill="x")
                
    def add_disease():
        name = entry_add_name.get().strip()
        symptoms = entry_add_symptoms.get().strip()
        desc = entry_add_description.get().strip()
        treatment = entry_add_treatment.get().strip()
        if not (name and symptoms and desc and treatment):
            messagebox.showwarning("Warning", "All fields are required!")
            win.lift() 
        exists = call_function('disease_exists', int, [name])
        if exists == 1:
            messagebox.showwarning("Warning", f"Disease '{name}' already exists!")
            win.lift()
        cur = None
        try:
            cur = conn.cursor()
            new_id_var = cur.var(oracledb.NUMBER)
            cur.callproc('add_disease_details', 
                         (name, desc, symptoms, treatment, current_user_name, new_id_var))
            conn.commit()
            messagebox.showinfo("Success", f"Disease '{name}' added successfully!")
            win.lift()      
            entry_add_name.delete(0, tk.END)
            entry_add_symptoms.delete(0, tk.END)
            entry_add_description.delete(0, tk.END)
            entry_add_treatment.delete(0, tk.END)
            refresh_diseases_list()
            refresh_all_disease_windows()            
        except oracledb.Error as err:
            conn.rollback()
            messagebox.showerror("Database Error", f"An error occurred: {err}")
            win.lift()
        finally:
            if cur:
                cur.close()

    left = tk.Frame(win, bg=PANEL_BG, width=480)
    left.pack(side="left", fill="both", expand=False, padx=12, pady=12)

    right = tk.Frame(win, bg=PANEL_BG)
    right.pack(side="right", fill="both", expand=True, padx=12, pady=12)
    
    right_right = tk.Frame(right, bg=PANEL_BG)
    right_right.pack(side="right", fill="both", expand=True, padx=12, pady=12)
    
    right_left = tk.Frame(right, bg=PANEL_BG)
    right_left.pack(side="left", fill="both", expand=True, padx=12, pady=12)
    
    tk.Label(left, text="➕ Add New Disease", font=big_font(18,"bold"), 
             bg=PANEL_BG, fg=ACCENT_DEEP).pack(anchor="w", pady=(4,10))
    
    tk.Label(left, text="Disease Name:", font=big_font(13), bg=PANEL_BG).pack(anchor="w", pady=(8,2))
    entry_add_name = tk.Entry(left, font=big_font(14), width=32)
    entry_add_name.pack(pady=4)

    tk.Label(left, text="Symptoms (comma separated):", font=big_font(13), bg=PANEL_BG).pack(anchor="w", pady=(8,2))
    entry_add_symptoms = tk.Entry(left, font=big_font(14), width=32)
    entry_add_symptoms.pack(pady=4)

    tk.Label(left, text="Description:", font=big_font(13), bg=PANEL_BG).pack(anchor="w", pady=(8,2))
    entry_add_description = tk.Entry(left, font=big_font(14), width=32)
    entry_add_description.pack(pady=4)

    tk.Label(left, text="Treatment (comma separated):", font=big_font(13), bg=PANEL_BG).pack(anchor="w", pady=(8,2))
    entry_add_treatment = tk.Entry(left, font=big_font(14), width=32)
    entry_add_treatment.pack(pady=4)

    tk.Button(left, text="Add Disease", bg=ACCENT_PINK, fg="white", font=big_font(14,"bold"),
              bd=0, command=add_disease, activebackground=ACCENT_DEEP, 
              width=20, height=2).pack(pady=16)
    
    try:
        image_add_1 = Image.open('download.jpg')  
        image_add_1.thumbnail((350, 300))  
        photo_add_1 = ImageTk.PhotoImage(image_add_1)
        label_add_1 = tk.Label(left, image=photo_add_1, bg=PANEL_BG, borderwidth=2, relief="solid")
        label_add_1.image = photo_add_1 
        label_add_1.pack(pady=10, padx=10)
    except Exception as e:
        print(f"Could not load image: {e}")
        
    tk.Label(right_right, text="📋 Existing Diseases:", font=big_font(16,"bold"), 
             bg=PANEL_BG, fg=ACCENT_DEEP).pack(anchor="w", pady=(4,8))
    
    disease_count_label = tk.Label(right_right, text="", font=big_font(11), bg=PANEL_BG, fg="#666")
    disease_count_label.pack(anchor="w")
    
    disease_list_canvas = tk.Canvas(right_right, bg=PANEL_BG, highlightthickness=0)
    disease_scroll = tk.Scrollbar(right_right, orient="vertical", command=disease_list_canvas.yview)
    disease_list_frame = tk.Frame(disease_list_canvas, bg=PANEL_BG)
    
    disease_list_frame.bind("<Configure>", 
                           lambda e: disease_list_canvas.configure(scrollregion=disease_list_canvas.bbox("all")))
    disease_list_canvas.create_window((0,0), window=disease_list_frame, anchor="nw")
    disease_list_canvas.configure(yscrollcommand=disease_scroll.set)
    disease_list_canvas.pack(side="left", fill="both", expand=True, padx=(6,0), pady=6)
    disease_scroll.pack(side="right", fill="y", pady=6)

    refresh_diseases_list()

    diseases = get_all_diseases()
    disease_count_label.config(text=f"Total: {len(diseases)} diseases")

    register_disease_window(win, lambda: [refresh_diseases_list(), 
                                          disease_count_label.config(text=f"Total: {len(get_all_diseases())} diseases")])

def open_delete_window():
    def refresh_diseases():
        for widget in disease_list_frame.winfo_children():
            widget.destroy()
        
        diseases = get_all_diseases()
        
        if not diseases:
            tk.Label(disease_list_frame, text="No diseases in database.", 
                    font=big_font(12, "italic"), bg=PANEL_BG, fg="#999").pack(anchor="w", pady=10, padx=6)
        else:
            for i, disease in enumerate(diseases, 1):
                disease_frame = tk.Frame(disease_list_frame, bg="#fff", relief="solid", bd=1)
                disease_frame.pack(anchor="w", pady=3, padx=6, fill="x")
                
                tk.Label(disease_frame, text=f"{i}. {disease.capitalize()}", 
                        font=big_font(12), bg="#fff", fg=TEXT_COLOR,
                        anchor="w", padx=10, pady=5).pack(fill="x")
    def delete_disease():
        name = entry_delete_name.get().strip()
        if not name:
            messagebox.showwarning("Warning", "Please enter disease name to delete!")
            win.lift()        
        if not messagebox.askyesno("Confirm Delete", 
                                   f"Are you sure you want to permanently delete '{name}'?\n\n"
                                   "This will remove all associated symptoms and treatments."):
            win.lift()
        cur = None
        try: 
            cur = conn.cursor()
            cur.callproc('delete_disease_by_name', (name, current_user_name))
            conn.commit()
            messagebox.showinfo("Success", f"Disease '{name}' deleted successfully!")
            win.lift()
            entry_delete_name.delete(0, tk.END)
            refresh_diseases()
            refresh_all_disease_windows()
        except oracledb.DatabaseError as err:
            conn.rollback()
            error_obj, = err.args
            if error_obj.code == 20001:
                messagebox.showerror("Error", f"Disease '{name}' not found in database.")
                win.lift()
            elif error_obj.code == 20002:
                messagebox.showerror("Error", error_obj.message)
                win.lift()
            else:
                messagebox.showerror("Database Error", f"An error occurred:\n{error_obj.message}")
                win.lift()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Unexpected error: {str(e)}")
            win.lift()
        finally:
            if cur:
                cur.close()

    win = tk.Toplevel(root)
    win.title("Delete Disease")
    win.geometry("900x1120")
    win.config(bg=PANEL_BG)
        
    left = tk.Frame(win, bg=PANEL_BG, width=480)
    left.pack(side="left", fill="both", expand=False, padx=12, pady=12)   
    right = tk.Frame(win, bg=PANEL_BG)
    right.pack(side="right", fill="both", expand=True, padx=12, pady=12)
    tk.Label(left, text="🗑️ Delete Disease", font=big_font(18,"bold"), 
             bg=PANEL_BG, fg="#d9534f").pack(anchor="w", pady=(4,10))    
    tk.Label(left, text="Disease Name:", font=big_font(13), bg=PANEL_BG).pack(anchor="w", pady=(8,2))
    entry_delete_name = tk.Entry(left, font=big_font(14), width=32)
    entry_delete_name.pack(pady=4)    
    tk.Button(left, text="Delete Disease", command=delete_disease, bg="#ff4d4d", fg="white",
              font=big_font(14,"bold"), bd=0, activebackground="#dd2b2b", 
              width=20, height=2).pack(pady=16)    
    tk.Label(left, text="⚠️ Warning: This action cannot be undone!", 
             font=big_font(11), bg=PANEL_BG, fg="#d9534f").pack(pady=6)    
    try:
        image_add_1 = Image.open('download (9).jpg')
        image_add_1.thumbnail((350, 250)) 
        photo_add_1 = ImageTk.PhotoImage(image_add_1)
        label_add_1 = tk.Label(left, image=photo_add_1, bg=PANEL_BG, borderwidth=2, relief="solid")
        label_add_1.image = photo_add_1 
        label_add_1.pack(pady=10, padx=10)
    except Exception as e:
        print(f"Could not load image: {e}")              
    tk.Label(right, text="📋 Existing Diseases:", font=big_font(16,"bold"), 
             bg=PANEL_BG, fg=ACCENT_DEEP).pack(anchor="w", pady=(4,8))    
    disease_count_label = tk.Label(right, text="", font=big_font(11), bg=PANEL_BG, fg="#666")
    disease_count_label.pack(anchor="w")    
    disease_list_canvas = tk.Canvas(right, bg=PANEL_BG, highlightthickness=0)
    disease_scroll = tk.Scrollbar(right, orient="vertical", command=disease_list_canvas.yview)
    disease_list_frame = tk.Frame(disease_list_canvas, bg=PANEL_BG)    
    disease_list_frame.bind("<Configure>", 
                           lambda e: disease_list_canvas.configure(scrollregion=disease_list_canvas.bbox("all")))
    disease_list_canvas.create_window((0,0), window=disease_list_frame, anchor="nw")
    disease_list_canvas.configure(yscrollcommand=disease_scroll.set)
    disease_list_canvas.pack(side="left", fill="both", expand=True, padx=(6,0), pady=6)
    disease_scroll.pack(side="right", fill="y", pady=6)
    refresh_diseases()    
    diseases = get_all_diseases()   
    disease_count_label.config(text=f"Total: {len(diseases)} diseases")
    register_disease_window(win, lambda: [refresh_diseases(), 
                                          disease_count_label.config(text=f"Total: {len(get_all_diseases())} diseases")])

def open_update_window():   
    def refresh_diseases():
        for widget in disease_list_frame.winfo_children():
            widget.destroy()       
        diseases = get_all_diseases()      
        if not diseases:
            tk.Label(disease_list_frame, text="No diseases in database.", 
                    font=big_font(12, "italic"), bg=PANEL_BG, fg="#999").pack(anchor="w", pady=10, padx=6)
        else:
            for i, disease in enumerate(diseases, 1):
                disease_frame = tk.Frame(disease_list_frame, bg="#fff", relief="solid", bd=1)
                disease_frame.pack(anchor="w", pady=3, padx=6, fill="x")     
                           
                def on_click(d=disease):
                    entry_update_old_name.delete(0, tk.END)
                    entry_update_old_name.insert(0, d)                
                label = tk.Label(disease_frame, text=f"{i}. {disease.capitalize()}", 
                        font=big_font(12), bg="#fff", fg=TEXT_COLOR,
                        anchor="w", padx=10, pady=5, cursor="hand2")
                label.pack(fill="x")
                label.bind("<Button-1>", lambda e, d=disease: on_click(d))
                
    def update_disease():
        old_name = entry_update_old_name.get().strip()        
        new_name = entry_update_new_name.get().strip()
        new_name = new_name if new_name else None
        new_symp = entry_update_new_symp.get().strip()
        new_symp = new_symp if new_symp else None
        new_desc = entry_update_description.get().strip()
        new_desc = new_desc if new_desc else None
        new_treat = entry_update_treatment.get().strip()
        new_treat = new_treat if new_treat else None
        if not old_name:
            messagebox.showwarning("Warning", "Enter the existing disease name to update!")
            win.lift()        
        if not (new_name or new_desc or new_treat or new_symp):
            messagebox.showwarning("Warning", "Enter at least one new value to update!")
            win.lift()
        cur = None
        try:
            cur = conn.cursor()
            cur.callproc('update_disease_details', 
                         (old_name, new_name, new_desc, new_symp, new_treat, current_user_name))
            
            conn.commit()
            messagebox.showinfo("Success", f"Disease '{old_name}' updated successfully!")
            win.lift()
            entry_update_old_name.delete(0, tk.END)
            entry_update_new_name.delete(0, tk.END)
            entry_update_new_symp.delete(0, tk.END)
            entry_update_description.delete(0, tk.END)
            entry_update_treatment.delete(0, tk.END)

            refresh_diseases()
            refresh_all_disease_windows()

        except oracledb.DatabaseError as err:
            conn.rollback()
            error_obj, = err.args
            
            if error_obj.code == 20001:
                messagebox.showerror("Error", f"Disease '{old_name}' not found in database.")
                win.lift()
            elif error_obj.code == 20003:
                messagebox.showerror("Error", f"Disease name '{new_name}' already exists.")
                win.lift()
            elif error_obj.code == 20004:
                messagebox.showerror("Error", error_obj.message)
                win.lift()
            else:
                messagebox.showerror("Database Error", f"An error occurred:\n{error_obj.message}")
                win.lift()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Unexpected error: {str(e)}")
            win.lift()
        finally:
            if cur:
                cur.close()

    win = tk.Toplevel(root)
    win.title("Update Disease")
    win.geometry("1200x1560")
    win.config(bg=PANEL_BG)

    left = tk.Frame(win, bg=PANEL_BG, width=520)
    left.pack(side="left", fill="both", expand=False, padx=12, pady=12)
    right = tk.Frame(win, bg=PANEL_BG)
    right.pack(side="right", fill="both", expand=True, padx=12, pady=12)

    tk.Label(left, text="📝 Update Disease Information", 
             font=big_font(18,"bold"), bg=PANEL_BG, fg=ACCENT_DEEP).pack(anchor="w", pady=(4,10))

    tk.Label(left, text="Existing Disease Name (Required):", 
             bg=PANEL_BG, font=big_font(13, "bold"), fg=ACCENT_DEEP).pack(anchor="w", pady=(8,2))
    entry_update_old_name = tk.Entry(left, width=36, font=big_font(14))
    entry_update_old_name.pack(pady=6)

    tk.Label(left, text="─" * 50, bg=PANEL_BG, fg="#d0d0d0").pack(pady=8)
    tk.Label(left, text="Update Fields (leave empty to keep current value):", 
             bg=PANEL_BG, font=big_font(11, "italic")).pack(anchor="w")

    tk.Label(left, text="New Name:", bg=PANEL_BG, font=big_font(13)).pack(anchor="w", pady=(8,2))
    entry_update_new_name = tk.Entry(left, width=36, font=big_font(14))
    entry_update_new_name.pack(pady=4)

    tk.Label(left, text="New Symptoms (comma-separated):", 
             bg=PANEL_BG, font=big_font(13)).pack(anchor="w", pady=(8,2))
    entry_update_new_symp = tk.Entry(left, width=36, font=big_font(14))
    entry_update_new_symp.pack(pady=4)

    tk.Label(left, text="New Description:", bg=PANEL_BG, font=big_font(13)).pack(anchor="w", pady=(8,2))
    entry_update_description = tk.Entry(left, width=36, font=big_font(14))
    entry_update_description.pack(pady=4)

    tk.Label(left, text="New Treatment (comma-separated):", 
             bg=PANEL_BG, font=big_font(13)).pack(anchor="w", pady=(8,2))
    entry_update_treatment = tk.Entry(left, width=36, font=big_font(14))
    entry_update_treatment.pack(pady=4)

    tk.Button(left, text="Update Disease", command=update_disease, 
              bg=ACCENT_PINK, fg="white", font=big_font(14,"bold"), 
              bd=0, activebackground=ACCENT_DEEP, width=20, height=2).pack(pady=16)
    try:
        image_add_1 = Image.open('download (7).jpg')  
        image_add_1.thumbnail((350, 250)) 
        photo_add_1 = ImageTk.PhotoImage(image_add_1)
        label_add_1 = tk.Label(left, image=photo_add_1, bg=PANEL_BG, borderwidth=2, relief="solid")
        label_add_1.image = photo_add_1 
        label_add_1.pack(pady=10, padx=10)
    except Exception as e:
        print(f"Could not load image: {e}")

    tk.Label(right, text="📋 Existing Diseases (click to select):", 
             font=big_font(16,"bold"), bg=PANEL_BG, fg=ACCENT_DEEP).pack(anchor="w", pady=(4,8))
    
    tk.Label(right, text="💡 Click on any disease name to auto-fill", 
             font=big_font(10, "italic"), bg=PANEL_BG, fg="#666").pack(anchor="w")
    
    disease_count_label = tk.Label(right, text="", font=big_font(11), bg=PANEL_BG, fg="#666")
    disease_count_label.pack(anchor="w", pady=(4,0))
    
    disease_list_canvas = tk.Canvas(right, bg=PANEL_BG, highlightthickness=0)
    disease_scroll = tk.Scrollbar(right, orient="vertical", command=disease_list_canvas.yview)
    disease_list_frame = tk.Frame(disease_list_canvas, bg=PANEL_BG)
    
    disease_list_frame.bind("<Configure>", 
                           lambda e: disease_list_canvas.configure(scrollregion=disease_list_canvas.bbox("all")))
    disease_list_canvas.create_window((0,0), window=disease_list_frame, anchor="nw")
    disease_list_canvas.configure(yscrollcommand=disease_scroll.set)
    disease_list_canvas.pack(side="left", fill="both", expand=True, padx=(6,0), pady=6)
    disease_scroll.pack(side="right", fill="y", pady=6)

    refresh_diseases()
    
    diseases = get_all_diseases()
    disease_count_label.config(text=f"Total: {len(diseases)} diseases")

    register_disease_window(win, lambda: [refresh_diseases(), 
                                          disease_count_label.config(text=f"Total: {len(get_all_diseases())} diseases")])

def open_signup_window(parent):
    
    signup_win = tk.Toplevel(root)
    signup_win.title("Signup Page")
    signup_win.geometry("520x420")
    signup_win.state("zoomed")
    signup_win.config(bg=PANEL_BG)
    
    image18 = Image.open('images (3).jpg')
    image18.thumbnail((400,400))
    image17 = ImageTk.PhotoImage(image18)
    label13 = tk.Label(signup_win, image=image17, bg='#fff6fb', borderwidth=6)
    label13.image = image17
    label13.place(x=300, y=86)
    tk.Label(signup_win, text="Signup", font=big_font(22,"bold"), bg=PANEL_BG).pack(pady=12)
    tk.Label(signup_win, text="Username (use prefix code for admin):", bg=PANEL_BG, font=big_font(13)).pack()
    username_entry = tk.Entry(signup_win, width=36, font=big_font(14)); username_entry.pack(pady=8)
    tk.Label(signup_win, text="Password:", bg=PANEL_BG, font=big_font(13)).pack()
    password_entry = tk.Entry(signup_win, width=36, show="*", font=big_font(14)); password_entry.pack(pady=8)
    tk.Label(signup_win, text="Phone (for password reset):", bg=PANEL_BG, font=big_font(13)).pack()
    phone_entry = tk.Entry(signup_win, width=36, font=big_font(14)); phone_entry.pack(pady=8)
    tk.Label(signup_win, text="Role (admin/user):", bg=PANEL_BG, font=big_font(13)).pack()
    role_var = tk.StringVar(value="user")
    role_menu = ttk.OptionMenu(signup_win, role_var, "user", "user", "admin"); role_menu.config(width=12); role_menu.pack(pady=8)

  
    def signup():
        username = username_entry.get().strip()  
        password = password_entry.get().strip()
        phone = phone_entry.get().strip()
        role = role_var.get().strip()
        if not (username and password and phone):
            messagebox.showwarning("Warning", "All fields are required!")
            signup_win.lift()
        role = 'admin' if username.startswith('dr.') else 'user'
        try:
            flag = call_proc_with_flag('register_user', (username, password, phone,role)) 
        
            if flag == 1:
                messagebox.showinfo("Success", f"User '{username}' registered! Please login.")
                signup_win.destroy()

                username_entry.delete(0, tk.END)
                password_entry.delete(0, tk.END)
                phone_entry.delete(0, tk.END)
            elif flag == -1:
                messagebox.showwarning("Warning", "Username already exists! Try another.")
                signup_win.lift()
            elif flag == -2:
                messagebox.showerror("Error", "Registration failed. Check your inputs.")
                signup_win.lift()
            else:
                messagebox.showerror("Error", "Unexpected error during registration.")
                signup_win.lift()
    
        except oracledb.Error as err:
            messagebox.showerror("Database Error", f"Signup failed: {err}")
            signup_win.lift()
    tk.Button(signup_win, text="Signup", bg=ACCENT_PINK, fg="white", width=18, font=big_font(14,"bold"),
              command=signup, bd=0, activebackground=ACCENT_DEEP).pack(pady=10)
    tk.Button(signup_win, text="Cancel", bg="#f06f8b", fg="white", width=12, font=big_font(12,"bold"),
              command=signup_win.destroy, bd=0).pack(pady=6)

def open_login_frame():
    for w in root.winfo_children():
        if not isinstance(w, tk.Menu):
            try:
                w.destroy()
            except:
                pass

    def toggle_password():
        if show_password_var.get():
            password_entry.config(show="")
        else:
            password_entry.config(show="*")

    login_frame = tk.Frame(root, borderwidth=8, bg='#fff6fb')
    login_frame.pack(fill="both", expand=True)

    head2 = tk.Label(login_frame, text='Skin Disease Treatment Recommender', font=("Arial",34),
                     foreground='#b91c6b', background='#fff6fb')
    head2.place(x=20, y=20)
    try:
        image6 = Image.open('images.png')
        image5 = ImageTk.PhotoImage(image6)
        label2 = tk.Button(login_frame, image=image5, bg='#fff6fb', bd=0, command=who_url,borderwidth=1)
        label2.image = image5
        label2.place(x=1200, y=50)
    except Exception:
        pass

    try:
        image8 = Image.open('images (3).jpg')
        image8.thumbnail((700,700))
        image7 = ImageTk.PhotoImage(image8)
        label3 = tk.Label(login_frame, image=image7, bg='#fff6fb', borderwidth=6)
        label3.image = image7
        label3.place(x=70, y=316)
    except Exception:
        pass
    
    login_title = tk.Label(login_frame, text="🔐 Login", font=("Arial", 44), bg="#fff6fb", fg="#b91c6b")
    login_title.place(x=770, y=220)

    ttk.Label(login_frame, text='USERNAME:', font=('Arial', 25, 'bold'), background='#fff6fb').place(y=360, x=430)
    username_entry = ttk.Entry(login_frame, width=36, font=('Arial', 20, 'bold'))
    username_entry.place(x=650, y=360)
    
    ttk.Label(login_frame, text='PASSWORD:', font=('Arial', 25, 'bold'), background='#fff6fb').place(y=425, x=430)
    password_entry = ttk.Entry(login_frame, width=36, font=('Arial', 20), show="*")
    password_entry.place(x=650, y=427)
    
    show_password_var = tk.BooleanVar()
    show_password_checkbox = tk.Checkbutton(login_frame, text="Show Password",font=('Arial', 13,'bold'),
                                            background='#fff6fb', variable=show_password_var, command=toggle_password)
    show_password_checkbox.place(x=1240, y=430)
    
    def check_login():
        username = username_entry.get().strip()
        password = password_entry.get().strip()
        if not username or not password:
            messagebox.showwarning("Warning", "Please enter both username and password.")
            login_frame.lift()
        try:
            cur = conn.cursor()
            out_role = cur.var(str)
            cur.callproc('validate_login', [username, password, out_role])
            role = out_role.getvalue()
            cur.close()
            if role is None:
                messagebox.showerror("Login failed", "Wrong username or password.")
                login_frame.lift()
            else:
                messagebox.showinfo("Success", f"Welcome, {role}!")
                open_main_window(username, role)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            login_frame.lift()

    def forgot_password():
        win = tk.Toplevel(root)
        win.title("Forgot Password")
        win.geometry("360x220")
        win.config(bg=PANEL_BG)
        tk.Label(win, text="Username:", bg=PANEL_BG).pack(pady=6)
        entry_uname = tk.Entry(win); entry_uname.pack()
        tk.Label(win, text="Phone (registered):", bg=PANEL_BG).pack(pady=6)
        entry_phone = tk.Entry(win); entry_phone.pack()
        tk.Label(win, text="New Password:", bg=PANEL_BG).pack(pady=6)
        entry_new = tk.Entry(win, show="*"); entry_new.pack()
        
        def reset_now():
            uname = entry_uname.get().strip()
            phone = entry_phone.get().strip()
            newpwd = entry_new.get().strip()
            if not (uname and phone and newpwd):
                messagebox.showwarning("Warning", "All fields required")
                win.lift()
            try:
                success = call_proc_with_flag('reset_password_by_phone', (uname, phone, newpwd))
                if success == 1:
                    messagebox.showinfo("Reset", "Password reset successfully.")
                    win.destroy()
                else:
                    messagebox.showerror("Error", "Username and phone do not match.")
                    win.lift()
            except Exception as e:
                messagebox.showerror("Error", str(e))
                win.lift()

        tk.Button(win, text="Reset Password", bg=ACCENT_PINK, fg="white", command=reset_now).pack(pady=10)

    tk.Button(login_frame, text="Login", bg='#ff7fb6', width=14, fg='white', font=('Arial', 12, 'bold'),
              command=check_login, borderwidth=3).place(x=950, y=470)
    tk.Button(login_frame, text="Forget Password", font=('Arial', 12,'bold'), width=16,
                      command=forgot_password, borderwidth=3, bg="#fff1f7", fg='#6b4858').place(x=650, y=470)
    tk.Button(login_frame, text="Signup", bg="#fff1f7", fg="#b91c6b",font=('Arial', 12, 'bold'),
              width=14, borderwidth=3, command=lambda: open_signup_window(login_frame)).place(x=1100, y=470)
    tk.Button(login_frame, text="Cancel", bg="#fff1f7",font=('Arial', 12, 'bold'), fg="#b91c6b",
              width=14, borderwidth=3, command=root.destroy).place(x=800, y=470)

current_role = None

def open_main_window(username, role):
    global current_role
    global current_user_name  
   
    current_user_name = username
    current_role = role
    for w in root.winfo_children():
        if not isinstance(w, tk.Menu):
            try:
                w.destroy()
            except:
                pass

    header = tk.Frame(root, bg=ACCENT_PINK, height=160)
    header.pack(fill="x", side="top"); header.pack_propagate(False)
    tk.Label(header, text="Skin Disease Treatment Recommender", font=big_font(28,"bold"),
                 bg=ACCENT_PINK, fg="white").pack(expand=True)
    
    greet_name = username.capitalize() if not username.lower().startswith("adm") else username[3:].capitalize()
    tk.Label(root, text=f"Welcome, {greet_name}!", font=big_font(20,"bold"), fg=TEXT_COLOR, bg=THEME_BG).pack(pady=(14,6))
    
    total_diseases = call_function('get_disease_count', int)
    tk.Label(root, text=f"Total Diseases in System: {total_diseases}", font=big_font(14), fg="#5b2b3a", bg=THEME_BG).pack(pady=(0,8))
    
    try:
        image28 = Image.open('anime-style-doctor-pastel-color-600nw-2578665133.webp')
        image28.thumbnail((400,200))
        image27 = ImageTk.PhotoImage(image28)
        label23 = tk.Label(root, image=image27, bg='#fff6fb', borderwidth=6)
        label23.image = image27
        label23.pack()
    except Exception:
        pass
    
    actions = tk.Frame(root, bg=THEME_BG); actions.pack(pady=8)
    left_side = tk.Frame(actions, bg=THEME_BG); left_side.pack(side="left", padx=20, anchor="n")
    tk.Label(left_side, text="Smart diagnosis suggestions ", font=big_font(18,"bold"), bg=THEME_BG).pack(pady=6)

    button_frame = tk.Frame(actions, bg=THEME_BG); button_frame.pack(side="left", padx=40, pady=10)
    
    def open_show_window():
        """Smart Symptom Search Window with working search functionality"""
        win = tk.Toplevel(root)
        win.title("Smart Symptom Search")
        win.geometry("1200x760")
        win.config(bg=PANEL_BG)
        win.state("zoomed")

        win.symptom_checkboxes = {}
        win.symptom_vars = {}

        def update_symptom_checkboxes(*args):
            """Filter symptoms based on search text"""
            search_term = search_var.get().lower().strip()
            if not search_term:
                for symptom, cb in win.symptom_checkboxes.items():
                    cb.pack(anchor="w", pady=2, padx=6)
            else:
                # Filter based on search term
                for symptom, cb in win.symptom_checkboxes.items():
                    if search_term in symptom.lower():
                        cb.pack(anchor="w", pady=2, padx=6)
                    else:
                        cb.pack_forget()

        def select_all():
            search_term = search_var.get().lower().strip()
            for symptom, var in win.symptom_vars.items():
                if not search_term or search_term in symptom.lower():
                    var.set(1)

        def clear_all():
            for var in win.symptom_vars.values():
                var.set(0)

        def get_recommendation():
            selected_symptoms = [symptom.lower() for symptom, var in win.symptom_vars.items() if var.get() == 1]
        
            if not selected_symptoms:
                messagebox.showwarning("Warning", "Please select at least one symptom.")
                win.lift()
        
            sym_csv = ','.join(selected_symptoms)
        
            try:
                cur = conn.cursor()
                rc = cur.var(oracledb.CURSOR)
                cur.callproc('recommend_by_symptoms', [sym_csv, rc])
                res = rc.getvalue().fetchall()
                
                top3_text.config(state='normal')
                top3_text.delete('1.0', tk.END)
                result_text.config(state='normal')
                result_text.delete('1.0', tk.END)
            
                if res:
                    for i, r in enumerate(res[:3]):
                        name = r[1]
                        perc = r[4]
                        matched = r[3]
                        desc = r[2]
                        treatments = r[6]
                        top3_text.insert(tk.END, f"{i+1}. {name.upper()} - {perc}% Match\n", "disease_name")
                        top3_text.insert(tk.END, f"   Matching Symptoms: {matched}\n")
                        top3_text.insert(tk.END, f"   Description: {desc}\n")
                        top3_text.insert(tk.END, f"   Treatment: {treatments}\n")
                        top3_text.insert(tk.END, f"{'-'*80}\n\n")
                    for r in res:
                        name = r[1]
                        perc = r[4]
                        matched = r[3]
                        desc = r[2]
                        symptoms = r[5]
                        treatments = r[6]
                        result_text.insert(tk.END, f"Disease: {name.upper()}\n", "bold")
                        result_text.insert(tk.END, f"Match Percentage: {perc}%\n")
                        result_text.insert(tk.END, f"Matching Symptoms: {matched}\n")
                        result_text.insert(tk.END, f"All Symptoms: {symptoms}\n")
                        result_text.insert(tk.END, f"Description: {desc}\n")
                        result_text.insert(tk.END, f"Treatment: {treatments}\n")
                        result_text.insert(tk.END, f"{'-'*80}\n\n")
                        
                else:
                    top3_text.insert(tk.END, "No matching disease found for the selected symptoms.\n\n")
                    top3_text.insert(tk.END, "Suggestions:\n")
                    top3_text.insert(tk.END, "• Try selecting different symptom combinations\n")
                    top3_text.insert(tk.END, "• Select fewer symptoms to broaden search\n")
                    top3_text.insert(tk.END, "• Consult a healthcare professional\n")
                
                    result_text.insert(tk.END, "No matching diseases found.")
            
                top3_text.config(state='disabled')
                result_text.config(state='disabled')
                rc.getvalue().close()
                cur.close()
            
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred while searching:\n{str(e)}")
                win.lift()

    # Banner Frame
        banner_frame = tk.Frame(win, bg=PANEL_BG)
        banner_frame.pack(fill="x", padx=12, pady=(10,6))
    
        tk.Label(banner_frame, text="🔍 Smart Symptom Search", 
                 font=big_font(20,"bold"), bg=PANEL_BG, fg=ACCENT_DEEP).pack(anchor="w", padx=8)
    
        tk.Label(banner_frame, text="Select your symptoms to get disease recommendations", 
                 font=big_font(12), bg=PANEL_BG, fg="#666").pack(anchor="w", padx=8)

        control_frame = tk.Frame(win, bg=PANEL_BG)
        control_frame.pack(fill="x", padx=12, pady=6)

        tk.Label(control_frame, text="Search Symptoms:", 
             font=big_font(13), bg=PANEL_BG).grid(row=0, column=0, sticky="w", padx=(0,8))
    
        search_var = tk.StringVar()
        search_var.trace("w", update_symptom_checkboxes)  
    
        search_entry = tk.Entry(control_frame, textvariable=search_var, 
                           font=big_font(15), width=40)
        search_entry.grid(row=0, column=1, sticky="w", padx=(0,12))

        tk.Button(control_frame, text="Select All", command=select_all, 
              bg=ACCENT_PINK, fg="white", font=big_font(13,"bold"), 
              bd=0, width=12).grid(row=0, column=2, padx=6)
    
        tk.Button(control_frame, text="Clear All", command=clear_all, 
              bg="#f7b7cc", fg=TEXT_COLOR, font=big_font(13,"bold"), 
              bd=0, width=12).grid(row=0, column=3, padx=6)
    
        tk.Button(control_frame, text="🔬 Get Recommendation", command=get_recommendation, 
              bg=ACCENT_DEEP, fg="white", font=big_font(15,"bold"), 
              bd=0, width=20).grid(row=0, column=4, padx=12)

        main = tk.Frame(win, bg=PANEL_BG)
        main.pack(fill="both", expand=True, padx=12, pady=8)

        left_col = tk.Frame(main, bg=PANEL_BG, width=480)
        left_col.pack(side="left", fill="both", expand=False, padx=(0,8))

        right_col = tk.Frame(main, bg=PANEL_BG)
        right_col.pack(side="right", fill="both", expand=True)

        tk.Label(left_col, text="Select Symptoms:", 
             font=big_font(16,"bold"), bg=PANEL_BG).pack(anchor="w", pady=(4,6))

        symptom_count_label = tk.Label(left_col, text="", 
                                   font=big_font(11), bg=PANEL_BG, fg="#666")
        symptom_count_label.pack(anchor="w", pady=(0,6))

        symptom_canvas = tk.Canvas(left_col, bg=PANEL_BG, highlightthickness=0)
        symptom_scroll = tk.Scrollbar(left_col, orient="vertical", command=symptom_canvas.yview)
        sym_frame = tk.Frame(symptom_canvas, bg=PANEL_BG)
    
        sym_frame.bind("<Configure>", 
                       lambda e: symptom_canvas.configure(scrollregion=symptom_canvas.bbox("all")))
        symptom_canvas.create_window((0,0), window=sym_frame, anchor="nw")
        symptom_canvas.configure(yscrollcommand=symptom_scroll.set)
        symptom_canvas.pack(side="left", fill="both", expand=True)
        symptom_scroll.pack(side="right", fill="y")

        try:
            symptoms = get_all_symptoms()
            symptom_count_label.config(text=f"Total symptoms available: {len(symptoms)}")
        
            for s in symptoms:
                var = tk.IntVar()
                cb = tk.Checkbutton(sym_frame, text=s.capitalize(), 
                              variable=var, bg=PANEL_BG, 
                              font=big_font(13),
                              activebackground=PANEL_BG,
                              selectcolor="white")
                cb.pack(anchor="w", pady=3, padx=6)

                win.symptom_vars[s] = var
                win.symptom_checkboxes[s] = cb
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load symptoms:\n{str(e)}")
            win.lift()

        tk.Label(right_col, text="🏆 Top 3 Most Likely Diseases:", 
             font=big_font(16,"bold"), bg=PANEL_BG, fg=ACCENT_DEEP).pack(anchor="w", pady=(8,4))
    
        top3_text = scrolledtext.ScrolledText(right_col, width=70, height=10, 
                                         font=big_font(13), wrap="word",
                                         bg="#fffaf0", relief="solid", bd=1)
        top3_text.pack(pady=6, fill="x", expand=False)
        top3_text.config(state='disabled')

        top3_text.tag_config("disease_name", font=big_font(14, "bold"), foreground=ACCENT_DEEP)
    
        tk.Label(right_col, text="📋 All Matching Diseases (Detailed):", 
             font=big_font(16,"bold"), bg=PANEL_BG, fg=TEXT_COLOR).pack(anchor="w", pady=(12,4))
    
        result_text = scrolledtext.ScrolledText(right_col, width=70, height=20, 
                                           font=big_font(12), wrap="word",
                                           bg="white", relief="solid", bd=1)
        result_text.pack(pady=6, fill="both", expand=True)
        result_text.config(state='disabled')

        result_text.tag_config("bold", font=big_font(13, "bold"), foreground=ACCENT_DEEP)

        instruction_text = ("💡 Tip: Type in the search box to filter symptoms. "
                       "Select multiple symptoms for better accuracy.")
        tk.Label(right_col, text=instruction_text, 
             font=big_font(10, "italic"), bg=PANEL_BG, 
             fg="#666", wraplength=650, justify="left").pack(anchor="w", pady=(8,0))

        search_entry.focus()

    def open_search_window():
        win = tk.Toplevel(root)
        win.title("Search Disease")
        win.geometry("1000x520")
        win.config(bg=PANEL_BG)
        win.state("zoomed")
        
        tk.Label(win, text="Search Disease by Name", font=big_font(20,"bold"), bg=PANEL_BG).pack(pady=10)
        tk.Label(win, text="Enter Disease Name:", font=big_font(14), bg=PANEL_BG).place(x=20,y=65)
        name = tk.Entry(win, width=60, font=big_font(14)); name.pack(padx=20, pady=6)

        def search():
            q = name.get().strip()
            if q == '':
                messagebox.showwarning("Warning", "Enter disease name")
                win.lift()
            
            try:
                rows = call_refcursor('get_diseases_refcur', ())
                result.delete("1.0", tk.END)
                found = False
                for r in rows:
                    dname = r[1]
                    if q.lower() in dname.lower():
                        found = True
                        desc = call_function('get_disease_description', str, [dname])
                        if desc == 'No description found.':
                            continue
                        result.insert(tk.END, f"Name: {r[1]}\nSymptoms: {r[3]}\nDescription: {r[2]}\nTreatment: {r[4]}\n{'-'*60}\n")
                if not found:
                    result.insert(tk.END, "No disease found.")
            except Exception as e:
                messagebox.showerror("Error", str(e))
                win.lift()

        tk.Button(win, text="Search", bg=ACCENT_PINK, fg="white", font=big_font(14,"bold"), command=search, bd=0,
                  activebackground=ACCENT_DEEP).pack(pady=8)
        result = scrolledtext.ScrolledText(win, width=100, height=18, font=big_font(14)); result.pack(padx=10, pady=10, fill="both", expand=True)

    btn1 = tk.Button(button_frame, text="Smart Symptom Search", bg=ACCENT_PINK, fg="white", font=big_font(16,"bold"),
                     width=28, height=2, command=open_show_window); btn1.grid(row=0, column=0, padx=6, pady=8)
    btn2 = tk.Button(button_frame, text="Search Disease", bg=ACCENT_PINK, fg="white", font=big_font(16,"bold"),
                     width=28, height=2, command=open_search_window); btn2.grid(row=0, column=1, padx=6, pady=8)

    if current_role == 'admin':
        admin_card = tk.Frame(root, bg=PANEL_BG, bd=0)
        admin_card.pack(pady=12, padx=14, fill="x")
        def style_hover(widget, normal_bg, hover_bg):
            def on_enter(e): widget.config(bg=hover_bg)
            def on_leave(e): widget.config(bg=normal_bg)
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            
        tk.Label(admin_card, text="Admin Tools", font=big_font(18,"bold"), bg=PANEL_BG).pack(anchor="w", padx=12, pady=(8,4))
        admin_buttons = tk.Frame(admin_card, bg=PANEL_BG)
        admin_buttons.pack(anchor="w", padx=12, pady=6)
        
        a1_frame, a1 = create_fancy_button(admin_buttons, "Add Disease", open_add_window, icon="➕")
        a1_frame.grid(row=0, column=0, padx=6, pady=8)
        a2_frame, a2 = create_fancy_button(admin_buttons, "Update Disease", open_update_window, icon="📝")
        a2_frame.grid(row=0, column=1, padx=6, pady=8)
        a3_frame, a3 = create_fancy_button(admin_buttons, "Delete Disease", open_delete_window, icon="❌")
        a3_frame.grid(row=0, column=2, padx=6, pady=8)
        a4_frame, a4 = create_fancy_button(admin_buttons, "View Log Data", open_log_window, icon="📜")
        a4_frame.grid(row=0, column=3, padx=6, pady=8)
        
        for w in [a1,a2,a3,a4]:
            style_hover(w, ACCENT_PINK, ACCENT_DEEP)
    bottom = tk.Frame(root, bg=THEME_BG); bottom.pack(side="bottom", fill="x", pady=12)
    tk.Button(bottom, text="Exit", bg="#ff8fa3", fg="white", font=big_font(14,"bold"), width=12, height=1, bd=0, command=root.destroy).pack()
    tk.Label(root, text="© 2025 Smart Health System | AI & DS Dept.", font=big_font(12,"italic"), bg=THEME_BG, fg="#7a5566").pack(side="bottom", pady=6)

def on_close():
    if messagebox.askyesno(title="Quiting",message="Do you really want to QUIT?"):
        root.destroy()
        
open_login_frame()
root.protocol("WM_DELETE_WINDOW",on_close)
root.mainloop()
conn.close()