"""
PDFLocker - Main UI
A simple, privacy-focused PDF password locker.
No network calls. No telemetry. No stored passwords.
"""
import threading
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from crypto import encrypt_pdf, verify_encrypted, compute_sha256
from validators import check_password_strength, is_valid_pdf, RECOMMENDED_MIN_LENGTH
from utils import get_default_output_path


APP_NAME = "PDFLocker"  # Rename in setup_app.py when you pick the final name.
VERSION = "1.0.0"

# Light mode as requested
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class PDFLockerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(f"{APP_NAME} v{VERSION}")
        self.geometry("580x720")
        self.resizable(False, False)

        self.input_path: str | None = None
        self.is_processing: bool = False

        self._build_ui()

    # --------------------------------------------------------------- UI build
    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(pady=(20, 10), padx=20, fill="x")

        ctk.CTkLabel(
            header,
            text=APP_NAME,
            font=ctk.CTkFont(size=26, weight="bold"),
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Password-protect your PDFs locally. No cloud. No tracking.",
            font=ctk.CTkFont(size=12),
            text_color="gray40",
        ).pack(anchor="w", pady=(2, 0))

        # Step 1: File selection
        file_frame = self._section_frame("1. Select PDF")

        self.file_label = ctk.CTkLabel(
            file_frame,
            text="No file selected",
            text_color="gray50",
            anchor="w",
        )
        self.file_label.pack(padx=15, pady=5, fill="x")

        self.browse_btn = ctk.CTkButton(
            file_frame,
            text="Browse PDF...",
            command=self.browse_file,
            height=35,
        )
        self.browse_btn.pack(padx=15, pady=(5, 15), fill="x")

        # Step 2: Password
        pwd_frame = self._section_frame("2. Set Password")

        self.password_entry = ctk.CTkEntry(
            pwd_frame,
            placeholder_text="Enter password",
            show="\u2022",
            height=35,
        )
        self.password_entry.pack(padx=15, pady=5, fill="x")
        self.password_entry.bind("<KeyRelease>", self._on_password_change)

        self.confirm_entry = ctk.CTkEntry(
            pwd_frame,
            placeholder_text="Confirm password",
            show="\u2022",
            height=35,
        )
        self.confirm_entry.pack(padx=15, pady=5, fill="x")

        self.show_password_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            pwd_frame,
            text="Show password",
            variable=self.show_password_var,
            command=self._toggle_password_visibility,
        ).pack(anchor="w", padx=15, pady=5)

        # Strength indicator
        self.strength_label = ctk.CTkLabel(
            pwd_frame,
            text="Strength: Empty",
            anchor="w",
            text_color="gray50",
        )
        self.strength_label.pack(padx=15, pady=(5, 2), fill="x")

        self.strength_bar = ctk.CTkProgressBar(pwd_frame, height=8)
        self.strength_bar.pack(padx=15, pady=(0, 5), fill="x")
        self.strength_bar.set(0)

        self.feedback_label = ctk.CTkLabel(
            pwd_frame,
            text="",
            text_color="gray50",
            anchor="w",
            font=ctk.CTkFont(size=11),
            wraplength=500,
            justify="left",
        )
        self.feedback_label.pack(padx=15, pady=(0, 15), fill="x")

        # Step 3: Encryption level
        enc_frame = self._section_frame("3. Encryption Strength")

        self.aes_var = ctk.StringVar(value="AES-256 (Recommended)")
        ctk.CTkOptionMenu(
            enc_frame,
            values=["AES-256 (Recommended)", "AES-128 (Older viewers)"],
            variable=self.aes_var,
            height=35,
        ).pack(padx=15, pady=(5, 15), fill="x")

        # Action button
        self.lock_btn = ctk.CTkButton(
            self,
            text="Lock PDF",
            command=self.lock_pdf,
            height=45,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#2e7d32",
            hover_color="#1b5e20",
        )
        self.lock_btn.pack(padx=20, pady=(10, 10), fill="x")

        # Status bar
        self.status_label = ctk.CTkLabel(
            self,
            text="Ready",
            text_color="gray50",
            font=ctk.CTkFont(size=11),
        )
        self.status_label.pack(pady=(0, 5))

        # Privacy footer
        ctk.CTkLabel(
            self,
            text="All processing happens on this device. No internet required.",
            text_color="gray60",
            font=ctk.CTkFont(size=10, slant="italic"),
        ).pack(pady=(0, 10))

    def _section_frame(self, title: str) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(self, corner_radius=10)
        frame.pack(padx=20, pady=8, fill="x")
        ctk.CTkLabel(
            frame,
            text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(anchor="w", padx=15, pady=(10, 5))
        return frame

    # --------------------------------------------------------------- Handlers
    def browse_file(self):
        path = filedialog.askopenfilename(
            title="Select PDF to lock",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
        )
        if not path:
            return

        valid, msg = is_valid_pdf(path)
        if not valid:
            messagebox.showerror("Invalid file", msg)
            return

        self.input_path = path
        self.file_label.configure(text=Path(path).name, text_color="black")
        self._update_status("File ready")

    def _toggle_password_visibility(self):
        show = "" if self.show_password_var.get() else "\u2022"
        self.password_entry.configure(show=show)
        self.confirm_entry.configure(show=show)

    def _on_password_change(self, event=None):
        password = self.password_entry.get()
        result = check_password_strength(password)

        self.strength_label.configure(
            text=f"Strength: {result['label']}",
            text_color=result["color"],
        )
        progress = (result["score"] + 1) / 5 if password else 0
        self.strength_bar.set(progress)
        self.strength_bar.configure(progress_color=result["color"])
        self.feedback_label.configure(text=result["feedback"])

    def lock_pdf(self):
        if self.is_processing:
            return

        if not self.input_path:
            messagebox.showerror("No file", "Please select a PDF file first.")
            return

        password = self.password_entry.get()
        confirm = self.confirm_entry.get()

        if not password:
            messagebox.showerror("No password", "Please enter a password.")
            return

        if password != confirm:
            messagebox.showerror("Mismatch", "Passwords do not match.")
            return

        # Warn on short passwords but allow override.
        if len(password) < RECOMMENDED_MIN_LENGTH:
            if not messagebox.askyesno(
                "Short password",
                f"Password is shorter than {RECOMMENDED_MIN_LENGTH} characters. "
                "This is not recommended for confidential documents. Continue anyway?",
            ):
                return

        strength = check_password_strength(password)
        if strength["score"] < 2:
            if not messagebox.askyesno(
                "Weak password",
                f"Password strength is rated {strength['label']}. "
                "This could be cracked relatively quickly. Continue anyway?",
            ):
                return

        output_path = get_default_output_path(self.input_path)
        if Path(output_path).exists():
            if not messagebox.askyesno(
                "File exists",
                f"{Path(output_path).name} already exists in the same folder. Overwrite?",
            ):
                return

        aes_256 = "256" in self.aes_var.get()

        self._set_processing(True)
        thread = threading.Thread(
            target=self._encrypt_thread,
            args=(self.input_path, output_path, password, aes_256),
            daemon=True,
        )
        thread.start()
        # Clear local references; the thread has its own copies. Python strings
        # are immutable so this is best-effort, but we avoid keeping extras.
        password = None
        confirm = None

    def _encrypt_thread(self, input_path, output_path, password, aes_256):
        try:
            self._update_status("Encrypting...")
            success, message = encrypt_pdf(
                input_path, output_path, password, aes_256=aes_256
            )

            if not success:
                self.after(0, lambda: messagebox.showerror("Encryption failed", message))
                return

            self._update_status("Verifying...")
            if not verify_encrypted(output_path, password):
                self.after(
                    0,
                    lambda: messagebox.showerror(
                        "Verification failed",
                        "The file was written but could not be re-opened "
                        "with the password. Please try again.",
                    ),
                )
                return

            self._update_status("Computing hash...")
            file_hash = compute_sha256(output_path)

            self.after(0, lambda: self._show_success(output_path, file_hash))

        finally:
            # Best-effort: drop the password reference.
            password = None
            self.after(0, lambda: self._set_processing(False))

    def _set_processing(self, processing: bool):
        self.is_processing = processing
        state = "disabled" if processing else "normal"
        self.lock_btn.configure(
            state=state,
            text="Processing..." if processing else "Lock PDF",
        )
        self.browse_btn.configure(state=state)

    def _update_status(self, text: str):
        self.after(0, lambda: self.status_label.configure(text=text))

    def _show_success(self, output_path: str, file_hash: str):
        self.status_label.configure(
            text=f"\u2713 Saved: {Path(output_path).name}",
            text_color="#2e7d32",
        )

        # Clear password fields immediately after success.
        self.password_entry.delete(0, "end")
        self.confirm_entry.delete(0, "end")
        self._on_password_change()

        messagebox.showinfo(
            "Success",
            f"PDF locked successfully.\n\n"
            f"Saved to:\n{output_path}\n\n"
            f"SHA-256 (for your records):\n{file_hash}",
        )


def main():
    app = PDFLockerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
