"""Model: local inertial dead reckoning, with initial stationary calibration."""
import csv
from pathlib import Path
import numpy as np

G = 9.80665


def rotation_matrix(rotvec):
    """Rodrigues formula: rotation vector in radians -> 3x3 matrix."""
    angle = np.linalg.norm(rotvec)
    if angle < 1e-12:
        return np.eye(3)
    x, y, z = rotvec / angle
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(angle)*K + (1-np.cos(angle))*(K @ K)


class PositionExperiment:
    def __init__(self, calibration_time=2.0):
        self.calibration_time = calibration_time
        self.reset()

    def reset(self):
        self.last_us = None
        self.elapsed = 0.0
        self.calibration = []
        self.ready = False
        self.start_time = None
        self.R = np.eye(3)
        self.v = np.zeros(3)
        self.r = np.zeros(3)
        self.positions = [self.r.copy()]
        self.rows = []
        self.a_prev = np.zeros(3)
        self.w_prev = np.zeros(3)

    def update(self, line):
        """Parse t_us, accel[g], gyro[deg/s]; update orientation and position."""
        fields = line.split(',')
        if len(fields) != 7:
            raise ValueError('Invalid data line: ' + line)
        t_us = int(fields[0])
        values = np.array([float(x) for x in fields[1:]])
        if not 0 <= t_us < 2**32 or not np.all(np.isfinite(values)):
            raise ValueError('Invalid IMU sample')
        f = values[:3] * G
        w = np.deg2rad(values[3:])
        dt = 0.0 if self.last_us is None else ((t_us-self.last_us) % 2**32)*1e-6
        if self.last_us is not None and (dt <= 0 or dt > 0.2):
            raise ValueError(f'IMU timing gap ({dt:.3f} s); restart measurement')
        self.last_us = t_us
        self.elapsed += dt

        if not self.ready:
            self.calibration.append(np.r_[f, w])
            self.rows.append([t_us, self.elapsed, '', 'calibration', *values, *(['']*9)])
            if self.elapsed >= self.calibration_time:
                samples = np.asarray(self.calibration)
                mean_f = samples[:, :3].mean(axis=0)
                if (abs(np.linalg.norm(mean_f)-G) > 0.8
                    or np.max(samples[:, :3].std(axis=0)) > 0.25
                    or np.max(samples[:, 3:].std(axis=0)) > 0.06
                    or np.linalg.norm(samples[:, 3:].mean(axis=0)) > 0.15):
                    raise ValueError('Calibration failed: keep Arduino completely still')
                self.gyro_bias = samples[:, 3:].mean(axis=0)
                z = mean_f / np.linalg.norm(mean_f)
                x = np.array([1., 0., 0.])
                if abs(x @ z) > 0.95:
                    x = np.array([0., 1., 0.])
                x = x - (x @ z)*z
                x /= np.linalg.norm(x)
                y = np.cross(z, x)
                self.R = np.vstack([x, y, z])
                # Only the component along initial gravity can be estimated here.
                self.accel_bias = mean_f - G*z
                self.w_prev = w - self.gyro_bias
                self.a_prev = self.R @ (f-self.accel_bias) - np.array([0., 0., G])
                self.start_time = self.elapsed
                self.ready = True
            return

        w = w - self.gyro_bias
        self.R = self.R @ rotation_matrix((self.w_prev+w)*dt/2)
        a = self.R @ (f-self.accel_bias) - np.array([0., 0., G])
        v = self.v + (self.a_prev+a)*dt/2
        self.r = self.r + (self.v+v)*dt/2
        self.v = v
        self.a_prev = a
        self.w_prev = w
        self.positions.append(self.r.copy())
        self.rows.append([t_us, self.elapsed, self.time, 'measurement', *values, *a, *self.v, *self.r])

    @property
    def time(self):
        return self.elapsed-self.start_time if self.ready else 0.0

    def save(self, filename):
        """Save raw samples, including calibration, and computed SI quantities."""
        with Path(filename).open('x', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['t_us','elapsed_s','time_s','phase','ax_g','ay_g','az_g',
                'wx_deg_s','wy_deg_s','wz_deg_s','ax_m_s2','ay_m_s2','az_m_s2',
                'vx_m_s','vy_m_s','vz_m_s','x_m','y_m','z_m'])
            writer.writerows(self.rows)
