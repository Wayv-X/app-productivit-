
import sqlite3
from datetime import datetime
from tkinter import messagebox

import customtkinter as ctk
from credits import CreditBank
from database import Database
from idle import get_idle_info
from timer import WorkTimer

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# 600 secondes en utilisation normale ; 10 secondes pour les tests.
IDLE_LIMIT = 10


class FocusApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.timer = WorkTimer()
        self.database = Database()
        self.credits = CreditBank()

        self.credits.add_work(
            self.database.get_total_work_seconds()
        )

        self.auto_pause_tick = None
        self.idle_notice = None
        self.idle_corrections = []
        self.idle_error_reported = False

        self.title("FocusApp - V1.4")
        self.geometry("780x660")
        self.minsize(700, 620)
        self.configure(fg_color="#111318")

        self.session_mode = "Travail classique"
        self.mode_locked = False
        self.mode_buttons = {}

        self.create_interface()
        self.update_credits()
        self.update_timer()

    def create_interface(self):
        # En-tête
        ctk.CTkLabel(
            self, text="FocusApp", font=("Segoe UI", 30, "bold")
        ).pack(pady=(25, 0))
        ctk.CTkLabel(
            self, text="Ton temps. Tes objectifs.",
            text_color="#9CA3AF", font=("Segoe UI", 13)
        ).pack(pady=(0, 20))

        # Objectif quotidien
        is_weekend = datetime.now().weekday() >= 5
        daily_goal = 60 if is_weekend else 20
        ctk.CTkLabel(
            self, text=f"Objectif quotidien : {daily_goal} minutes",
            font=("Segoe UI", 16), text_color="#818CF8"
        ).pack(pady=5)

        # Banque de crédits
        credit_frame = ctk.CTkFrame(
            self, fg_color="#1C2029", corner_radius=15
        )
        credit_frame.pack(padx=30, pady=(10, 5), fill="x")
        credit_frame.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(
            credit_frame, text="DÉTENTE DISPONIBLE",
            text_color="#9CA3AF", font=("Segoe UI", 12)
        ).grid(row=0, column=0, pady=(12, 0))
        self.credit_label = ctk.CTkLabel(
            credit_frame, text=self.credits.get_formatted_balance(),
            text_color="#4ADE80", font=("Consolas", 28, "bold")
        )
        self.credit_label.grid(row=1, column=0, pady=(0, 12))
        ctk.CTkLabel(
            credit_frame, text="TRAVAIL CUMULÉ",
            text_color="#9CA3AF", font=("Segoe UI", 12)
        ).grid(row=0, column=1, pady=(12, 0))
        self.daily_work_label = ctk.CTkLabel(
            credit_frame,
            text="00:00:00",
            text_color="#818CF8",
            font=("Consolas", 28, "bold")
        )
        self.daily_work_label.grid(
            row=1, column=1, pady=(0, 12)
        )

        # Sélection du type de session
        mode_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        mode_frame.pack(
            padx=30,
            pady=(10, 5),
            fill="x"
        )

        for column, mode in enumerate([
            "Travail classique",
            "Formation"
        ]):

            mode_frame.grid_columnconfigure(
                column,
                weight=1
            )

            selected = mode == self.session_mode

            button = ctk.CTkButton(
                mode_frame,
                text=mode,
                height=36,
                font=("Segoe UI", 13),
                fg_color=(
                    "#4F46E5" if selected else "#374151"
                ),
                hover_color=(
                    "#4338CA" if selected else "#4B5563"
                ),
                text_color="#FFFFFF",
                text_color_disabled="#9CA3AF",
                command=lambda m=mode: self.change_mode(m)
            )

            button.grid(
                row=0,
                column=column,
                padx=3,
                sticky="ew"
            )

            self.mode_buttons[mode] = button

        self.mode_description = ctk.CTkLabel(
            self, text="Pause automatique après 10 minutes d'inactivité",
            text_color="#9CA3AF", font=("Segoe UI", 12)
        )
        self.mode_description.pack()

        # Carte principale
        card = ctk.CTkFrame(self, fg_color="#1C2029", corner_radius=20)
        card.pack(padx=30, pady=20, fill="both", expand=True)
        ctk.CTkLabel(
            card, text="SESSION DE TRAVAIL", text_color="#9CA3AF",
            font=("Segoe UI", 13)
        ).pack(pady=(25, 5))
        self.timer_label = ctk.CTkLabel(
            card, text="00:00:00", font=("Consolas", 64, "bold")
        )
        self.timer_label.pack(pady=5)
        self.status_label = ctk.CTkLabel(
            card, text="Prêt à travailler", text_color="#9CA3AF",
            font=("Segoe UI", 14)
        )
        self.status_label.pack(pady=5)

        # Boutons
        buttons = ctk.CTkFrame(card, fg_color="transparent")
        buttons.pack(pady=20)
        self.start_button = ctk.CTkButton(
            buttons, text="Démarrer", command=self.start_timer,
            fg_color="#4F46E5", hover_color="#4338CA", width=140,
            height=42
        )
        self.start_button.grid(row=0, column=0, padx=5)
        self.pause_button = ctk.CTkButton(
            buttons, text="Pause", command=self.pause_timer,
            fg_color="#374151", hover_color="#4B5563", width=140,
            height=42, state="disabled"
        )
        self.pause_button.grid(row=0, column=1, padx=5)
        self.stop_button = ctk.CTkButton(
            buttons, text="Terminer", command=self.stop_timer,
            fg_color="#374151", hover_color="#4B5563", width=140,
            height=42, state="disabled"
        )
        self.stop_button.grid(row=0, column=2, padx=5)
        ctk.CTkLabel(
            self, text="Les grandes ambitions commencent par de petites sessions.",
            text_color="#9CA3AF", font=("Segoe UI", 12)
        ).pack(pady=(0, 15))

    
    def change_mode(self, mode):

        if self.mode_locked:
            return

        self.session_mode = mode

        for name, button in self.mode_buttons.items():

            selected = name == mode

            button.configure(
                fg_color=(
                    "#4F46E5" if selected else "#374151"
                ),
                hover_color=(
                    "#4338CA" if selected else "#4B5563"
                )
            )

        if mode == "Formation":
            description = (
                "Mode formation : "
                "détection d'inactivité désactivée"
            )
        else:
            description = (
                "Pause automatique après "
                "10 minutes d'inactivité"
            )

        self.mode_description.configure(
            text=description
        )


    
    def set_mode_locked(self, locked):

        if self.mode_locked == locked:
            return

        self.mode_locked = locked

        state = "disabled" if locked else "normal"

        for button in self.mode_buttons.values():
            button.configure(state=state)


    def start_timer(self):
        self.auto_pause_tick = None
        self.timer.start()
        self.set_mode_locked(True)
        if self.session_mode == "Formation":
            status = "Formation en cours"
        else:
            status = "Session de travail en cours"
        self.status_label.configure(text=status, text_color="#4ADE80")
        self.start_button.configure(state="disabled")
        self.pause_button.configure(state="normal")
        self.stop_button.configure(state="normal")

    def pause_timer(self):
        self.auto_pause_tick = None
        self.timer.pause()
        self.status_label.configure(
            text="Session en pause", text_color="#FBBF24"
        )
        self.start_button.configure(text="Reprendre", state="normal")
        self.pause_button.configure(state="disabled")

    
    def stop_timer(self):

        was_running = self.timer.running
        self.timer.pause()

        duration = int(self.timer.get_seconds())
        mode = self.session_mode

        # Sauvegarde de la session dans SQLite
        try:
            self.database.save_session(
                mode,
                duration,
                self.idle_corrections
            )

        except sqlite3.Error as error:

            messagebox.showerror(
                "Erreur de sauvegarde",
                "Impossible de sauvegarder ta session.\n"
                "Ton temps de travail est conservé.\n\n"
                f"Détail : {error}",
                parent=self
            )

            if was_running:
                self.timer.start()

            return

        # Réinitialisation après sauvegarde réussie
        self.auto_pause_tick = None
        self.close_idle_notice()
        self.timer.reset()
        self.idle_corrections.clear()

        # Calcul des crédits obtenus
        previous_balance = (
            self.credits.get_available_seconds()
        )

        self.credits.add_work(duration)

        new_balance = (
            self.credits.get_available_seconds()
        )

        earned_seconds = (
            new_balance - previous_balance
        )

        self.update_credits()

        worked = self.credits.format_duration(
            duration
        )

        earned = self.credits.format_duration(
            earned_seconds
        )

        self.status_label.configure(
            text=(
                f"Session sauvegardée : {worked}\n"
                f"Crédits obtenus : +{earned}"
            ),
            text_color="#4ADE80"
        )

        self.set_mode_locked(False)

        self.start_button.configure(
            text="Démarrer",
            state="normal"
        )

        self.pause_button.configure(
            state="disabled"
        )

        self.stop_button.configure(
            state="disabled"
        )


    def check_inactivity(self):
        if self.session_mode == "Formation":
            return
        if self.auto_pause_tick is not None:
            return
        if not self.timer.running:
            return
        try:
            last_input_tick, idle_seconds = get_idle_info()
        except OSError as error:
            if not self.idle_error_reported:
                print(error)
                self.idle_error_reported = True
            return
        self.idle_error_reported = False
        if (
            idle_seconds >= IDLE_LIMIT
            and self.timer.running_seconds() >= IDLE_LIMIT
        ):
            deducted = self.timer.pause_for_inactivity(idle_seconds)
            self.pause_timer()
            self.auto_pause_tick = last_input_tick
            self.start_button.configure(state="disabled")
            self.status_label.configure(
                text="Pause automatique - Inactivité", text_color="#FBBF24"
            )
            self.show_idle_notice(deducted)

    def finish_idle_notice(self):
        self.close_idle_notice()
        self.start_timer()

    def close_idle_notice(self):
        if self.idle_notice is not None and self.idle_notice.winfo_exists():
            self.idle_notice.destroy()
        self.idle_notice = None

    def show_idle_notice(self, deducted_seconds):
        self.close_idle_notice()
        notice = ctk.CTkToplevel(self)
        self.idle_notice = notice
        notice.title("FocusApp - Inactivité")
        notice.resizable(False, False)
        notice.attributes("-topmost", True)
        notice.configure(fg_color="#1C2029")
        width, height = 420, 340
        x = self.winfo_screenwidth() - width - 25
        y = self.winfo_screenheight() - height - 90
        notice.geometry(f"{width}x{height}+{x}+{y}")
        notice.protocol("WM_DELETE_WINDOW", self.finish_idle_notice)

        ctk.CTkLabel(
            notice, text="T'as disparu ?", font=("Segoe UI", 22, "bold")
        ).pack(pady=(15, 5))
        ctk.CTkLabel(
            notice,
            text="T'es toujours en train de bosser ou t'es parti conquérir le canapé ?",
            wraplength=360, font=("Segoe UI", 13)
        ).pack(pady=5)
        minutes, seconds = divmod(int(deducted_seconds), 60)
        ctk.CTkLabel(
            notice, text=f"Temps retiré : {minutes} min {seconds} s",
            text_color="#FBBF24"
        ).pack(pady=5)
        reason = ctk.CTkTextbox(notice, width=360, height=65)
        reason.pack(pady=(10, 5))
        feedback = ctk.CTkLabel(
            notice, text="Si tu travaillais, explique ce que tu faisais.",
            text_color="#9CA3AF", font=("Segoe UI", 11)
        )
        feedback.pack()

        def restore_time():
            justification = reason.get("1.0", "end").strip()
            if not justification:
                feedback.configure(
                    text="Une justification est obligatoire.",
                    text_color="#F87171"
                )
                return
            self.timer.restore_seconds(deducted_seconds)
            self.idle_corrections.append({
                "date": datetime.now().isoformat(),
                "seconds": deducted_seconds,
                "reason": justification,
            })
            self.finish_idle_notice()

        ctk.CTkButton(
            notice, text="Je travaillais - Récupérer mon temps",
            command=restore_time, width=360, fg_color="#4F46E5"
        ).pack(pady=(8, 5))
        ctk.CTkButton(
            notice, text="J'étais en pause", command=self.finish_idle_notice,
            width=360, fg_color="#374151"
        ).pack(pady=5)

    def refresh_daily_work(self):

        today = datetime.now().date()

        daily_seconds = (
            self.database.get_daily_work_seconds(today)
        )

        daily_goal = 60 if today.weekday() >= 5 else 20

        self.daily_work_label.configure(
            text=self.credits.format_duration(daily_seconds)
        )

        self.daily_goal_label.configure(
            text=f"Objectif quotidien : {daily_goal} minutes"
        )

        self.daily_work_date = today

    def update_credits(self):

        self.credit_label.configure(
            text=self.credits.get_formatted_balance()
        )

        self.refresh_daily_work()

    
    def update_timer(self):

        self.check_inactivity()

        if datetime.now().date() != self.daily_work_date:
            self.refresh_daily_work()

        self.timer_label.configure(
            text=self.timer.get_formatted_time()
        )

        self.after(200, self.update_timer)



if __name__ == "__main__":
    app = FocusApp()
    app.mainloop()
