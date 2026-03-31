import cv2
import numpy as np
import tkinter as tk
from PIL import Image, ImageTk

class VirtualPaintApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Virtual Paint")        # Virtual Paint Project

        # Webcam
        self.cap = cv2.VideoCapture(0)

        # Canvas
        self.canvas_img = None

        # Drawing state
        self.running = False
        self.prev_x, self.prev_y = 0, 0

        # Blue color range
        self.lower_blue = np.array([100, 150, 0])
        self.upper_blue = np.array([140, 255, 255])

        # UI
        self.label = tk.Label(root)
        self.label.pack()

        btn_frame = tk.Frame(root)
        btn_frame.pack()

        tk.Button(btn_frame, text="Start", command=self.start).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="Pause", command=self.pause).grid(row=0, column=1, padx=10)
        tk.Button(btn_frame, text="Clear", command=self.clear_canvas).grid(row=0, column=2, padx=10)
        tk.Button(btn_frame, text="Exit", command=self.exit_app).grid(row=0, column=3, padx=10)

        # Bind keyboard key 'q'
        self.root.bind('<q>', self.quit_with_key)
        self.root.bind('<Q>', self.quit_with_key)

        self.update_frame()

    def start(self):
        self.running = True

    def pause(self):
        self.running = False

    def clear_canvas(self):
        if self.canvas_img is not None:
            self.canvas_img = np.zeros_like(self.canvas_img)

    def exit_app(self):
        self.cap.release()
        self.root.destroy()

    # Function for Q key
    def quit_with_key(self, event):
        self.exit_app()

    def update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        frame = cv2.flip(frame, 1)

        if self.canvas_img is None:
            self.canvas_img = np.zeros_like(frame)

        if self.running:
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            mask = cv2.inRange(hsv, self.lower_blue, self.upper_blue)

            mask = cv2.erode(mask, None, iterations=2)
            mask = cv2.dilate(mask, None, iterations=2)

            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            if contours:
                c = max(contours, key=cv2.contourArea)

                if cv2.contourArea(c) > 1000:
                    x, y, w, h = cv2.boundingRect(c)
                    cx = x + w // 2
                    cy = y + h // 2

                    if self.prev_x != 0 and self.prev_y != 0:
                        cv2.line(self.canvas_img, (self.prev_x, self.prev_y), (cx, cy), (255, 0, 0), 5)

                    self.prev_x, self.prev_y = cx, cy
            else:
                self.prev_x, self.prev_y = 0, 0

        output = cv2.add(frame, self.canvas_img)

        # Convert to Tkinter image
        rgb = cv2.cvtColor(output, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb)
        imgtk = ImageTk.PhotoImage(image=img)

        self.label.imgtk = imgtk
        self.label.configure(image=imgtk)

        self.root.after(10, self.update_frame)


# Run app
root = tk.Tk()
app = VirtualPaintApp(root)
root.mainloop()



