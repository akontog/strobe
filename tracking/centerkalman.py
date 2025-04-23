import numpy as np
from filterpy.kalman import KalmanFilter

class CenterKalman:
    def __init__(self):
        self.kf = KalmanFilter(dim_x=4, dim_z=2)

        # State vector: [x, y, dx, dy]
        self.kf.x = np.array([0, 0, 0, 0])  # initial state

        # State transition matrix (motion model)
        self.kf.F = np.array([
            [1, 0, 1, 0],
            [0, 1, 0, 1],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ])

        # Measurement matrix: we only observe [x, y]
        self.kf.H = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0]
        ])

        # Initial uncertainty
        self.kf.P *= 1000.0

        # Measurement noise
        self.kf.R = np.eye(2) * 20

        # Process noise
        self.kf.Q = self.kf.Q =  np.eye(4) * 0.001

    def predict(self):
        self.kf.predict()
        return self.kf.x[:2]  # return predicted center (x, y)

    def update(self, center):
        """Update the filter with a new center measurement."""
        self.kf.update(np.array(center))

    def get_state(self):
        return self.kf.x.copy()
