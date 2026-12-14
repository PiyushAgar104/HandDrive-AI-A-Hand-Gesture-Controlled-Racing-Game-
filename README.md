# 🚗 HandDrive AI – Hand Gesture Controlled Racing Game

**HandDrive AI** is a real-time racing game built with Python, OpenCV, MediaPipe and Pygame. It allows players to control a racing car using hand movements detected through a webcam.

The project combines Computer Vision and Game Development to create an interactive, controller-free gaming experience.

## 🎮 Features

- **Hand Gesture Steering:** Move your hand left or right to control the player's car.
- **Real-Time Hand Tracking:** Detects hand landmarks using MediaPipe.
- **3-Lane Racing:** Drive through a road with incoming traffic.
- **Dynamic Difficulty:** Game speed increases as you progress.
- **Collision Detection:** Avoid enemy vehicles to survive.
- **Coin Collection:** Collect coins and increase your score.
- **Scoring System:** Earn points through gameplay.
- **Keyboard Controls:** Use keyboard controls when webcam tracking is unavailable.
- **Pause and Restart:** Manage your game session easily.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| OpenCV | Webcam input and image processing |
| MediaPipe | Hand landmark detection |
| Pygame | Game graphics, controls and gameplay |
| NumPy | Numerical operations |

## 📸 How It Works

1. The webcam captures live video.
2. OpenCV processes the camera frames.
3. MediaPipe detects hand landmarks.
4. The horizontal position of the hand is calculated.
5. The player's car moves according to the detected hand position.
6. Pygame renders the road, vehicles, coins and game interface.

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd HandDrive-AI
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install pygame opencv-python mediapipe numpy
```

### 4. Run the game

```bash
python main.py
```

Allow webcam access when prompted.

## 🎮 Controls

| Input | Action |
|---|---|
| Move hand left | Steer left |
| Move hand right | Steer right |
| A / Left Arrow | Move left |
| D / Right Arrow | Move right |
| P | Pause / Resume |
| R | Restart after Game Over |
| ESC | Exit |

## 💻 Requirements

- Python 3.10 recommended
- Webcam
- Windows / Linux system
- Working camera permissions

## 🚀 Future Improvements

- Realistic car sprites and road graphics.
- Improved hand gesture recognition.
- Multiple racing environments.
- Difficulty selection and game levels.
- Sound effects and background music.
- High-score leaderboard.
- Further FPS and latency optimization.

## 🎯 Learning Outcomes

This project helped explore:

- Real-time Computer Vision.
- Hand landmark detection.
- Coordinate mapping and motion smoothing.
- OpenCV and MediaPipe integration.
- Pygame game-loop development.
- Real-time input processing and optimization.

## 👨‍💻 Author

**Piyush Agar**

B.Tech – Artificial Intelligence & Data Science

GitHub: [PiyushAgar104](https://github.com/PiyushAgar104)

---

⭐ If you find this project interesting, consider giving it a star!
