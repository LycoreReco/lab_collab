import tkinter as tk
from tkinter import ttk, messagebox
import sys

# --- 1. Expert System Logic (Knowledge Base and Inference Engine) ---

class CovidExpertSystem:
    """
    A simple rule-based expert system for COVID-19 risk diagnosis.
    This class contains the Knowledge Base (rules) and the Inference Engine.
    """
    def __init__(self):
        # Define the list of symptoms (Facts) the system considers
        self.symptoms = {
            "fever": "Fever (chills, body aches)",
            "cough": "New or persistent cough",
            "shortness_of_breath": "Shortness of breath or difficulty breathing",
            "sore_throat": "Sore throat",
            "loss_of_taste_smell": "New loss of taste or smell",
            "fatigue": "Severe fatigue",
            "headache": "Persistent headache", # NEW SYMPTOM
            "diarrhea": "Diarrhea or other gastrointestinal issues" # NEW SYMPTOM
        }

        # Define the Knowledge Base (Rules). These rules use forward chaining.
        # Format: (Required_Symptoms, Diagnosis_Message, Color_Code)
        self.rules = [
            # Rule 1: CRITICAL Risk (Difficulty breathing is the most urgent indicator)
            (
                ["shortness_of_breath"],
                "🚨 CRITICAL RISK: Immediate medical attention required for breathing difficulty. Call emergency services now.",
                "#b22222" # Firebrick Red
            ),
            # Rule 2: HIGH Risk (Classic high-severity combination)
            (
                ["fever", "cough", "loss_of_taste_smell"],
                "🔴 HIGH RISK: Based on key symptoms, self-isolate immediately and seek testing/medical advice.",
                "red"
            ),
            # Rule 3: Moderate Risk (Combination of common and systemic symptoms)
            (
                ["fever", "diarrhea", "fatigue"],
                "🟠 MODERATE RISK: Monitor closely, isolate, and consider testing due to systemic symptoms.",
                "orange"
            ),
            # Rule 4: Mild Risk (Non-specific combination, but still concerning)
            (
                ["sore_throat", "headache", "fatigue"],
                "🟡 MILD RISK: Symptoms are non-specific but persistent. Monitor symptoms and rest. Avoid contact with others.",
                "gold"
            ),
            # Rule 5: Low Risk (Single specific symptom)
            (
                ["loss_of_taste_smell"],
                "⚠️ LOW RISK: Loss of taste/smell can be highly indicative. Get tested, even if other symptoms are absent.",
                "yellow"
            )
        ]

    def diagnose(self, facts: dict) -> tuple[str, str]:
        """
        The Inference Engine: Determines the diagnosis based on provided facts (symptoms).
        
        Args:
            facts (dict): A dictionary where keys are symptom names (e.g., 'fever')
                          and values are True (present) or False (absent).
        
        Returns:
            tuple[str, str]: The diagnosis message and the associated color code.
        """
        
        # 1. Identify which symptoms are present (Active Facts)
        active_facts = {symptom for symptom, is_present in facts.items() if is_present}

        # 2. Iterate through rules (Forward Chaining)
        # Rules are ordered by severity, so the first one that fires is the diagnosis.
        for required_symptoms, message, color in self.rules:
            # Check if ALL required symptoms for this rule are present in the active facts
            if all(symptom in active_facts for symptom in required_symptoms):
                # The rule fires! Return the diagnosis immediately.
                return message, color

        # 3. Default Fallbacks (If no rules fired)
        if not active_facts:
            return "🟢 NO RISK: You reported no symptoms. Stay vigilant and healthy!", "green"
        else:
            # The VAGUE SYMPTOMS message is used if symptoms are present but don't match any specific rule combination.
            return "🔵 VAGUE SYMPTOMS: Your reported symptoms do not match a defined high-risk pattern. Monitor closely and consult a professional if they worsen.", "blue"

# --- 2. Tkinter User Interface (skinter) ---

class DiagnosisApp:
    """
    Tkinter Application to interact with the CovidExpertSystem.
    """
    def __init__(self, master):
        self.master = master
        master.title("COVID-19 Rule-Based Diagnosis")
        # Increased height from 450 to 550 to prevent message truncation and accommodate new symptoms
        master.geometry("500x550") 
        master.resizable(False, False)

        # Initialize the Expert System
        self.expert_system = CovidExpertSystem()
        
        # Dictionary to hold the state (True/False) of each symptom checkbox
        self.symptom_vars = {} 
        
        # Set up the main frame
        self.main_frame = ttk.Frame(master, padding="20 20 20 20")
        self.main_frame.pack(fill='both', expand=True)

        # Title Label
        title_label = ttk.Label(self.main_frame, text="Simple COVID-19 Risk Assessment", 
                                font=('Inter', 14, 'bold'))
        title_label.pack(pady=(0, 15))

        # Instructions Label
        inst_label = ttk.Label(self.main_frame, text="Select all symptoms that apply:", 
                                font=('Inter', 10), foreground='#444')
        inst_label.pack(pady=(0, 10), anchor='w')

        # Symptom Checkbox Area
        self.create_symptom_checkboxes()

        # Diagnose Button
        self.diagnose_button = ttk.Button(self.main_frame, text="Diagnose Risk", 
                                         command=self.run_diagnosis)
        self.diagnose_button.pack(pady=20, fill='x', ipadx=10, ipady=5)

        # Result Label (Initial State)
        self.result_text = tk.StringVar()
        self.result_text.set("Select symptoms and click 'Diagnose Risk'.")
        # Added wraplength=450 to ensure text wraps correctly and is not truncated.
        self.result_label = ttk.Label(self.main_frame, textvariable=self.result_text, 
                                      font=('Inter', 11, 'bold'), anchor='center', 
                                      padding=10, background="#eee", wraplength=450, justify=tk.LEFT)
        self.result_label.pack(pady=(10, 0), fill='x')

        # Add User ID for the task requirement (showing current user in collaborative environment)
        self.add_user_id_display()


    def create_symptom_checkboxes(self):
        """Creates the checkboxes for all symptoms in the system."""
        
        # Create a scrollable frame for symptoms
        canvas = tk.Canvas(self.main_frame, height=220, borderwidth=0, highlightthickness=0) # Increased height
        v_scrollbar = ttk.Scrollbar(self.main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=v_scrollbar.set)

        # Pack the scrollbar and canvas
        v_scrollbar.pack(side="right", fill="y")
        canvas.pack(fill="x", pady=5)
        
        # Populate checkboxes
        for key, description in self.expert_system.symptoms.items():
            # tk.BooleanVar is used to store the state of the checkbox (True/False)
            var = tk.BooleanVar()
            self.symptom_vars[key] = var
            
            # Create and pack the checkbox
            cb = ttk.Checkbutton(scrollable_frame, text=description, variable=var, 
                                 style='TCheckbutton', onvalue=True, offvalue=False)
            cb.pack(anchor='w', padx=5, pady=2)


    def run_diagnosis(self):
        """
        Gathers facts from the GUI and feeds them into the Expert System.
        """
        # 1. Gather facts (symptoms present/absent) from the UI variables
        current_facts = {
            key: var.get() for key, var in self.symptom_vars.items()
        }
        
        # 2. Call the Inference Engine
        diagnosis_message, color_code = self.expert_system.diagnose(current_facts)
        
        # 3. Update the Result Label in the GUI
        self.result_text.set(diagnosis_message)
        self.result_label.config(background=color_code, foreground='white')
        
        # Optional: Show a brief confirmation (instead of messagebox)
        self.master.after(500, lambda: self.result_label.config(background='#eee', foreground='#333') if color_code != '#eee' else None)


    def add_user_id_display(self):
        """Adds a display for the current user ID (as required for collaborative apps)."""
        # Note: In a real environment, __app_id and __initial_auth_token would be available.
        try:
            # Placeholder for Firebase authentication check
            user_id = auth.currentUser.uid if 'auth' in globals() and 'currentUser' in auth and auth.currentUser else "Local/Guest User"
        except NameError:
            # Placeholder for local testing without Firebase setup
            user_id = "DEV-USER-001" 
        
        user_label = ttk.Label(self.main_frame, 
                               text=f"User ID (for collaboration): {user_id}",
                               font=('Inter', 8, 'italic'), foreground='#666')
        user_label.pack(side='bottom', anchor='e', pady=(10, 0))


# --- 3. Main Application Entry Point ---

def main():
    root = tk.Tk()
    # Apply a nice theme (using ttk for better appearance)
    style = ttk.Style(root)
    style.theme_use('clam')
    
    # Custom style for checkboxes
    style.configure('TCheckbutton', font=('Inter', 10), background=root.cget('bg'))

    app = DiagnosisApp(root)
    root.mainloop()

# To run the script, ensure you have Python and Tkinter installed.
if __name__ == "__main__":
    main()

# The system uses the simple rules in the CovidExpertSystem class and Tkinter (skinter)
# to create a user interface.
# The `diagnose` method implements the inference engine.
# The class structure also addresses the concept of "closure" by encapsulating data 
# (symptoms, rules) and logic (diagnose) within the object instance.
