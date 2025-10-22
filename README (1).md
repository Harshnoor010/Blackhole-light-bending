# 🌀 Black Hole Light Bending Simulation  
*A 2D visualization of gravitational lensing using Python and Pygame*

---

## 🌌 Overview
This project simulates **how light bends near a black hole** due to gravitational lensing — an effect predicted by **Einstein’s General Theory of Relativity**.  
It visually demonstrates how gravity distorts spacetime and alters the path of light rays, producing smooth curvatures or even trapping rays inside the event horizon.

You can move the black hole, change its mass, and toggle between **Newtonian** and **Relativistic (GR)** bending modes.

---

## 🧠 Physics Behind It

### Newtonian Approximation
In this mode, light is treated as a stream of particles experiencing a gravitational pull:
\[
a = -\frac{GM}{r^2}
\]
This model gives a rough idea of deflection but ignores spacetime curvature — light behaves as if “pulled” by gravity instead of following curved space.

### Relativistic Approximation
Einstein’s General Relativity predicts that mass curves spacetime, and light follows that curvature.  
To approximate this in 2D, we use:
\[
\theta = \frac{4GM}{rc^2}
\]
where \( G \) is the gravitational constant, \( M \) is the black hole’s mass, \( r \) is the ray’s distance, and \( c \) is the speed of light.  
This produces realistic curved trajectories and stronger bending near the event horizon.

---

## ⚙️ Features
✅ Real-time light bending in Newtonian and GR modes  
✅ Adjustable black hole mass using mouse scroll  
✅ Drag-and-drop black hole position  
✅ Toggle rays and velocity vectors  
✅ Display of FPS, trapped rays, and average deflection  
✅ Lightweight and optimized — runs smoothly on Intel Iris Graphics  

---

## 🪐 Controls
| Action | Key / Mouse |
|--------|--------------|
| Toggle Rays | `SPACE` |
| Switch Mode (Newtonian / GR) | `M` |
| Show Velocity Vectors | `V` |
| Change Mass | Scroll Up / Down |
| Move Black Hole | Left Click + Drag |
| Save Screenshot | `S` |
| Quit | `ESC` |

---

## 🧩 How to Run

**Requirements**
```bash
pip install pygame numpy
```

**Run the simulation**
```bash
python blackhole_simulation.py
```

---

## 📸 Screenshot
Example output in **GR Mode**:

![Black Hole Light Bending Screenshot](blackhole_snapshot.png)

The yellow lines are light rays.  
Notice how rays passing close to the black hole curve sharply, while some are trapped inside its gravitational well.

---

## 📘 Simplifications & Assumptions
- 2D space instead of full 3D spacetime curvature.  
- Light speed \( c \) and gravitational constant \( G \) are scaled for visual clarity.  
- Euler integration used for performance, not high-precision numerical relativity.  
- No redshift, time dilation, or photon frequency effects simulated (visual-only lensing).  

Despite these simplifications, the model successfully demonstrates the **qualitative physics** of gravitational lensing.

---

## 🧠 What I Learned
- How gravity affects light paths using both **Newtonian** and **Relativistic** models.  
- Implementation of **vector-based physics** and **numerical integration** in Pygame.  
- Balancing **accuracy, stability, and frame rate** in simulation code.  
- Clear visualization of abstract physics through computational models.  

---

## 🚀 Future Work
- **Multi-black-hole interactions** — visualizing gravitational interference.  
- **Real starfield background** with pixel warping for true lensing.  
- **Real scaling** with astronomical units and Schwarzschild radius.  
- **3D visualization** using OpenGL or Blender scripting.

---

## 👨‍💻 Author
**Harshnoor Singh**  
Aerospace Engineering Aspirant | Physics & AI Enthusiast  

📍 India  
🔗 [GitHub](#) | [LinkedIn](#)

---

⭐ *“What bends light isn’t just gravity — it’s the shape of space itself.”*
