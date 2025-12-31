import cv2
import numpy as np
import math
import os
import sys
from tkinter import filedialog, Tk

# --- INITIALIZATION ---
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' 

try:
    import mediapipe as mp
    mp_hands = mp.solutions.hands
    print("--- [OK] Sistem Hand Tracking Aktif ---")
except Exception as e:
    print(f"--- [ERROR] MediaPipe error: {e} ---")
    sys.exit()

# ==========================================
# CLASS VISION ENGINE (Materi 3, 4, 7, 8)
# ==========================================
class VisionEngine:
    @staticmethod
    def smart_segment(img):
        """Materi 8: Segmentasi & Background Removal"""
        if img.shape[2] == 3:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
        gray = cv2.cvtColor(img[:,:,:3], cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gray, 245, 255, cv2.THRESH_BINARY_INV)
        kernel = np.ones((3,3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        img[:, :, 3] = mask
        return img

    @staticmethod
    def apply_filters(img, mode):
        """Materi 3 & 4: Filtering & Edge Detection"""
        bgr = img[:, :, :3].copy()
        alpha = img[:, :, 3].copy()
        
        if mode == "CANNY":
            gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
            edge = cv2.Canny(gray, 70, 150)
            bgr = cv2.cvtColor(edge, cv2.COLOR_GRAY2BGR)
        elif mode == "BLUR":
            bgr = cv2.GaussianBlur(bgr, (25, 25), 0)
        elif mode == "THRESHOLD":
            gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
            _, th = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
            bgr = cv2.cvtColor(th, cv2.COLOR_GRAY2BGR)
            
        return cv2.merge([bgr[:,:,0], bgr[:,:,1], bgr[:,:,2], alpha])

# ==========================================
# CLASS UI ELEMENTS (Materi 1, 2, 14)
# ==========================================
class GeoUI:
    P_GREEN = (204, 229, 204)
    P_TEXT = (40, 40, 40)
    P_GRID = (210, 210, 210)

    @staticmethod
    def draw_background_elements(frame, mode, stats):
        h, w = frame.shape[:2]
        cx, cy = w//2, h//2
        
        # 1. Grid Koordinat Halus
        spacing = 60
        for x in range(cx % spacing, w, spacing):
            cv2.line(frame, (x, 0), (x, h), GeoUI.P_GRID, 1)
        for y in range(cy % spacing, h, spacing):
            cv2.line(frame, (0, y), (w, y), GeoUI.P_GRID, 1)
            
        # 2. Sumbu Utama (Kartesius)
        cv2.line(frame, (cx, 0), (cx, h), (0, 255, 255), 2) # Garis Vertikal (Y)
        cv2.line(frame, (0, cy), (w, cy), (0, 255, 255), 2) # Garis Horizontal (X)
        cv2.putText(frame, "Origin (0,0)", (cx+10, cy+25), 1, 1, (120, 120, 120), 1)

        # 3. HUD Panel Atas
        overlay = frame.copy()
        cv2.rectangle(overlay, (20, 20), (340, 210), GeoUI.P_GREEN, -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        cv2.rectangle(frame, (20, 20), (340, 210), (160, 190, 160), 2)
        
        cv2.putText(frame, f"MODE: {mode}", (35, 60), 1, 1.8, GeoUI.P_TEXT, 2)
        y_offset = 95
        for k, v in stats.items():
            cv2.putText(frame, f"{k}: {v}", (40, y_offset), 1, 1.1, (60, 60, 60), 1)
            y_offset += 25

    @staticmethod
    def draw_instructions(frame):
        h, w = frame.shape[:2]
        box_h = h // 5
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, h-box_h), (w, h), (255, 255, 255), -1)
        cv2.addWeighted(overlay, 0.9, frame, 0.1, 0, frame)
        cv2.line(frame, (0, h-box_h), (w, h-box_h), (200, 200, 200), 2)

        instr = [
            "MENU: [1] Rotasi  [2] Translasi  [3] Dilatasi  [4] Refleksi  | [F] Filter | [U] Upload | [R] Reset",
            "GESTURE: Gunakan Ibu Jari & Telunjuk. Jarak = Skala/Rotasi. Posisi tangan = Geser.",
            "REFLEKSI: Tangan ke Kiri Jauh (Mirror Y), Atas (Mirror X), atau Kanan Atas (Origin)."
        ]
        for i, t in enumerate(instr):
            cv2.putText(frame, t, (30, h-box_h + 35 + (i*25)), 1, 1.0, (50, 50, 50), 1)

# ==========================================
# MAIN APPLICATION (FIXED DILATASI)
# ==========================================
class GeoVisionApp:
    def __init__(self):
        self.hand_engine = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
        self.current_mode = "TRANSLASI"
        self.filter_mode = "NORMAL"
        
        # Transform Params
        self.tx, self.ty = 0, 0
        self.angle = 0.0
        self.scale = 1.0
        self.fh, self.fv = False, False
        
        # Memory
        self.m_dist = None
        self.m_ang = None
        
        self.obj_base = self.create_box()

    def create_box(self):
        img = np.zeros((200, 200, 4), dtype=np.uint8)
        cv2.rectangle(img, (30, 30), (170, 170), (255, 200, 200, 255), -1)
        cv2.rectangle(img, (30, 30), (170, 170), (150, 100, 100, 255), 4)
        return img

    def upload_image(self):
        root = Tk(); root.withdraw()
        path = filedialog.askopenfilename(); root.destroy()
        if path:
            img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
            if img is not None:
                img = cv2.resize(img, (220, 220))
                self.obj_base = VisionEngine.smart_segment(img)
                self.reset()

    def reset(self):
        self.tx = self.ty = 0
        self.angle = 0.0; self.scale = 1.0
        self.fh = self.fv = False

    def run(self):
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret: break
            frame = cv2.flip(frame, 1)
            h_f, w_f = frame.shape[:2]
            cx, cy = w_f // 2, h_f // 2

            # 1. GESTURE TRACKING
            res = self.hand_engine.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            if res.multi_hand_landmarks:
                lm = res.multi_hand_landmarks[0].landmark
                p1 = (int(lm[4].x * w_f), int(lm[4].y * h_f))
                p2 = (int(lm[8].x * w_f), int(lm[8].y * h_f))
                mid = ((p1[0]+p2[0])//2, (p1[1]+p2[1])//2)
                dist = math.hypot(p2[0]-p1[0], p2[1]-p1[1])
                ang = math.degrees(math.atan2(p2[1]-p1[1], p2[0]-p1[0]))

                if self.current_mode == "TRANSLASI":
                    self.tx, self.ty = mid[0] - cx, mid[1] - cy
                elif self.current_mode == "ROTASI":
                    if self.m_ang is not None: self.angle += (ang - self.m_ang)
                    self.m_ang = ang
                elif self.current_mode == "DILATASI":
                    if self.m_dist is not None and self.m_dist > 5:
                        # Logika perubahan skala yang smooth
                        diff = dist / self.m_dist
                        self.scale = np.clip(self.scale * diff, 0.15, 4.0)
                    self.m_dist = dist
                elif self.current_mode == "REFLEKSI":
                    self.fh = True if mid[0] < cx - 180 else False
                    self.fv = True if mid[1] < cy - 180 else False
                
                cv2.line(frame, p1, p2, (255, 255, 255), 2)
                cv2.circle(frame, mid, 6, (0, 0, 255), -1)
            else:
                self.m_dist = self.m_ang = None

            # 2. TRANSFORMATION ENGINE
            obj = VisionEngine.apply_filters(self.obj_base, self.filter_mode)
            if self.fh: obj = cv2.flip(obj, 1)
            if self.fv: obj = cv2.flip(obj, 0)
            
            # Rotate & Scale
            h_o, w_o = obj.shape[:2]
            nw, nh = max(1, int(w_o * self.scale)), max(1, int(h_o * self.scale))
            obj = cv2.resize(obj, (nw, nh))
            M = cv2.getRotationMatrix2D((nw//2, nh//2), -self.angle, 1.0)
            obj = cv2.warpAffine(obj, M, (nw, nh), flags=cv2.INTER_LINEAR, 
                                 borderMode=cv2.BORDER_CONSTANT, borderValue=(0,0,0,0))

            # 3. COMPOSITING (FIX ERROR BROADCAST)
            # Tentukan area tempel (ROI)
            y1 = cy + self.ty - nh // 2
            x1 = cx + self.tx - nw // 2
            y2, x2 = y1 + nh, x1 + nw # Pakai nh dan nw langsung supaya ukuran PASTI sama

            # Cek agar tidak keluar layar
            if y1 >= 0 and y2 < h_f and x1 >= 0 and x2 < w_f:
                alpha_map = obj[:, :, 3] / 255.0
                inv_alpha = 1.0 - alpha_map
                for c in range(3):
                    # Blending dengan koordinat yang dipaksa sama ukurannya dengan 'obj'
                    frame[y1:y2, x1:x2, c] = (alpha_map * obj[:, :, c] + inv_alpha * frame[y1:y2, x1:x2, c])

            # 4. UI
            stats = {"Pos": f"{self.tx},{self.ty}", "Scale": f"{self.scale:.2f}x", 
                     "Rot": f"{int(self.angle)}deg", "Mirror": f"H:{self.fh} V:{self.fv}", "F": self.filter_mode}
            GeoUI.draw_background_elements(frame, self.current_mode, stats)
            GeoUI.draw_instructions(frame)

            cv2.imshow("GeoVision Studio UAS - FINAL", frame)
            
            # 5. INPUT HANDLER (RESPONSIF)
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'): break
            elif key == ord('1'): self.current_mode = "ROTASI"
            elif key == ord('2'): self.current_mode = "TRANSLASI"
            elif key == ord('3'): self.current_mode = "DILATASI"
            elif key == ord('4'): self.current_mode = "REFLEKSI"
            elif key == ord('f'):
                flist = ["NORMAL", "CANNY", "BLUR", "THRESHOLD"]
                self.filter_mode = flist[(flist.index(self.filter_mode) + 1) % len(flist)]
            elif key == ord('u'): self.upload_image()
            elif key == ord('r'): self.reset()

        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    GeoVisionApp().run()