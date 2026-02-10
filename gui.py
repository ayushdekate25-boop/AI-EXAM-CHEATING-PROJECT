import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
import threading
import time
import cv2
from PIL import Image, ImageTk
from face_detector import count_faces


class ProctorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Exam Proctor - GUI")

        self.video_width = 640
        self.video_height = 480

        self.capture = None
        self.running = False

        # UI layout
        self.video_label = tk.Label(root)
        self.video_label.grid(row=0, column=0, rowspan=4, padx=10, pady=10)

        self.status_var = tk.StringVar(value="Initializing...")
        tk.Label(root, text="Status:", font=(None, 10, 'bold')).grid(row=0, column=1, sticky='w')
        self.status_label = tk.Label(root, textvariable=self.status_var, fg='#dffcf0')
        self.status_label.grid(row=0, column=2, sticky='w')

        tk.Label(root, text="Activity Log:", font=(None, 10, 'bold')).grid(row=1, column=1, columnspan=2, sticky='w')
        self.log = ScrolledText(root, width=40, height=12, state='disabled', wrap='word')
        self.log.grid(row=2, column=1, columnspan=2, padx=6, pady=6)

        self.start_btn = tk.Button(root, text="Start", command=self.start)
        self.start_btn.grid(row=3, column=1, sticky='ew', padx=6)
        self.stop_btn = tk.Button(root, text="Stop", command=self.stop, state='disabled')
        self.stop_btn.grid(row=3, column=2, sticky='ew', padx=6)

        # Timer (30 minutes)
        self.time_left = 30 * 60
        self.timer_var = tk.StringVar(value=self._format_time(self.time_left))
        tk.Label(root, text="Timer:", font=(None, 10, 'bold')).grid(row=4, column=0, sticky='w', padx=10)
        tk.Label(root, textvariable=self.timer_var, fg='#dffcf0').grid(row=4, column=1, sticky='w')

        # Detection interval (seconds)
        self.detect_interval = 3
        self._last_detect = 0

        # overlay rectangle percent of video
        self.overlay_pct = (0.58, 0.62)

        self.current_frame = None

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _format_time(self, t):
        m = t // 60
        s = t % 60
        return f"⏳ {m:02d}:{s:02d}"

    def log_event(self, msg):
        ts = time.strftime('%H:%M:%S')
        self.log.configure(state='normal')
        self.log.insert('end', f'[{ts}] {msg}\n')
        self.log.configure(state='disabled')
        self.log.yview('end')

    def start(self):
        if self.running:
            return
        # open camera
        self.capture = cv2.VideoCapture(0)
        if not self.capture.isOpened():
            messagebox.showerror('Camera Error', 'Unable to open the default camera.')
            return

        # set resolutions if supported
        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.video_width)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.video_height)

        self.running = True
        self.start_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        self.log_event('Camera started')
        self.status_var.set('Normal')

        # start loops
        self._last_detect = 0
        self._update_frame()
        self._countdown_tick()

    def stop(self):
        if not self.running:
            return
        self.running = False
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.log_event('Camera stopped')
        if self.capture:
            try:
                self.capture.release()
            except Exception:
                pass
            self.capture = None

    def _update_frame(self):
        if not self.running:
            return

        ret, frame = self.capture.read()
        if not ret:
            self.log_event('Failed to read frame')
            self.root.after(30, self._update_frame)
            return

        self.current_frame = frame.copy()

        # draw overlay rectangle
        h, w = frame.shape[:2]
        ow = int(w * self.overlay_pct[0])
        oh = int(h * self.overlay_pct[1])
        x1 = (w - ow) // 2
        y1 = (h - oh) // 2
        x2 = x1 + ow
        y2 = y1 + oh
        cv2.rectangle(frame, (x1, y1), (x2, y2), (110, 231, 183), 2)
        # hint text
        cv2.putText(frame, 'Place your face inside this box', (x1 + 8, y2 - 12),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (230, 230, 230), 1, cv2.LINE_AA)

        # convert BGR -> RGB then to ImageTk
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(img)
        imgtk = ImageTk.PhotoImage(image=img)

        self.video_label.imgtk = imgtk
        self.video_label.config(image=imgtk)

        # schedule detection periodically (using wall clock)
        now = time.time()
        if now - self._last_detect >= self.detect_interval:
            # run detection in thread so GUI keeps updating
            frame_for_detect = self.current_frame.copy() if self.current_frame is not None else None
            threading.Thread(target=self._run_detection, args=(frame_for_detect,), daemon=True).start()
            self._last_detect = now

        self.root.after(30, self._update_frame)

    def _run_detection(self, frame):
        if frame is None:
            return
        try:
            faces = count_faces(frame)
        except Exception as e:
            self.log_event(f'Detection error: {e}')
            return

        if faces == 0:
            status = 'No Face Detected'
        elif faces == 1:
            status = 'Normal'
        else:
            status = 'Multiple Faces Detected'

        # update status in main thread
        self.root.after(0, lambda: self._apply_status(status, faces))

    def _apply_status(self, status, faces):
        self.status_var.set(f"{status} ({faces})")
        color = '#6ee7b7' if status == 'Normal' else '#ff7a7a'
        self.status_label.config(fg=color)
        self.log_event(status)

    def _countdown_tick(self):
        if not self.running:
            return
        if self.time_left > 0:
            self.time_left -= 1
            self.timer_var.set(self._format_time(self.time_left))
        self.root.after(1000, self._countdown_tick)

    def on_close(self):
        self.stop()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = ProctorGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
