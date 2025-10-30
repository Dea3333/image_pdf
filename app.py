import tkinter as tk
from tkinter import filedialog, messagebox
from reportlab.pdfgen import canvas
from PIL import Image
import os
import threading
import time

class ImageToPDFConverter:
    def __init__(self, root):
        self.root = root
        self.image_paths = []
        self.output_pdf_name = tk.StringVar()
        self.selected_images_listbox = tk.Listbox(root, selectmode=tk.MULTIPLE, bg="#222", fg="#eee", font=("Arial", 10))
        self.status_label = None
        self.file_count_label = None

        self.initialize_ui()

    def initialize_ui(self):
        self.root.configure(bg="#111")

        title_label = tk.Label(self.root, text=" Image to PDF Converter", font=("Helvetica", 16, "bold"), fg="#CE0B22", bg="#111")
        title_label.pack(pady=15)

        btn_frame = tk.Frame(self.root, bg="#111")
        btn_frame.pack(pady=(0, 10))

        select_images_button = tk.Button(btn_frame, text=" Select Images", command=self.select_images, bg="#333", fg="white", width=15)
        select_images_button.grid(row=0, column=0, padx=5)

        clear_button = tk.Button(btn_frame, text=" Clear", command=self.clear_selection, bg="#333", fg="white", width=10)
        clear_button.grid(row=0, column=1, padx=5)

        self.selected_images_listbox.pack(pady=(0, 10), fill=tk.BOTH, expand=True)

        self.file_count_label = tk.Label(self.root, text="No images selected", fg="#aaa", bg="#111")
        self.file_count_label.pack()

        label = tk.Label(self.root, text="Enter output PDF name:", fg="#fff", bg="#111")
        label.pack()

        pdf_name_entry = tk.Entry(self.root, textvariable=self.output_pdf_name, width=40, justify='center', bg="#333", fg="#fff")
        pdf_name_entry.pack(pady=(0, 10))

        convert_button = tk.Button(self.root, text=" Convert to PDF", command=self.convert_images_to_pdf, bg="#CE0B22", fg="white", width=20, height=2)
        convert_button.pack(pady=(10, 20))

        self.status_label = tk.Label(self.root, text="", fg="white", bg="#111", font=("Arial", 11, "bold"))
        self.status_label.pack(pady=5)

    def select_images(self):
        self.image_paths = filedialog.askopenfilenames(
            title="Select Images",
            filetypes=[("Image files", "*.jpg;*.jpeg;*.png;*.bmp;*.tiff")]
        )
        self.update_selected_images_listbox()

    def clear_selection(self):
        self.image_paths = []
        self.selected_images_listbox.delete(0, tk.END)
        self.file_count_label.config(text="No images selected")

    def update_selected_images_listbox(self):
        self.selected_images_listbox.delete(0, tk.END)
        for image_path in self.image_paths:
            filename = os.path.basename(image_path)
            self.selected_images_listbox.insert(tk.END, filename)

        count = len(self.image_paths)
        self.file_count_label.config(text=f"{count} image{'s' if count != 1 else ''} selected")
        

    def convert_images_to_pdf(self):
        if not self.image_paths:
            messagebox.showerror("Error", "No images selected!")
            return

        output_pdf_name = self.output_pdf_name.get().strip()
        if not output_pdf_name:
            output_pdf_name = "output.pdf"
        elif not output_pdf_name.lower().endswith(".pdf"):
            output_pdf_name += ".pdf"

        output_pdf_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=output_pdf_name,
            title="Save PDF As"
        )
        if not output_pdf_path:
            return

        try:
            pdf = canvas.Canvas(output_pdf_path, pagesize=(612, 792))  

            for image_path in self.image_paths:
                img = Image.open(image_path)
                available_width = 540
                available_height = 720

                scale_factor = min(available_width / img.width, available_height / img.height)
                new_width = img.width * scale_factor
                new_height = img.height * scale_factor
                x_centered = (612 - new_width) / 2
                y_centered = (792 - new_height) / 2

                pdf.setFillColorRGB(1, 1, 1)
                pdf.rect(0, 0, 612, 792, fill=True, stroke=False)
                pdf.drawInlineImage(image_path, x_centered, y_centered, width=new_width, height=new_height)
                pdf.showPage()

            pdf.save()
            self.status_label.config(text=f" Saved: {os.path.basename(output_pdf_path)}", fg="#CE0B22")
            threading.Thread(target=self.flash_success).start()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to convert images: {e}")

    def flash_success(self):
        """Make success label blink for a short moment."""
        for _ in range(4):
            self.status_label.config(fg="#111")
            time.sleep(0.2)
            self.status_label.config(fg="#CE0B22")
            time.sleep(0.2)

def main():
    root = tk.Tk()
    root.title("Image to PDF Converter")
    converter = ImageToPDFConverter(root)
    root.geometry("420x650")
    root.minsize(400, 600)
    root.mainloop()

if __name__ == "__main__":
    main()
