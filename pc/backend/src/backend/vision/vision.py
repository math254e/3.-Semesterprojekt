import os
import cv2 as cv
import numpy as np
from pyzbar.pyzbar import decode


class Vision:
    def __init__(self, path_to_input = None):
        # Initialize the QR detector
        self.detector = cv.QRCodeDetector()
         
        # Initialize some values
        self.px_per_square = 120
        self.decimalCount = 1 # just how many didgits after the dot
        
        
        # checks if there is a given path to the input image else use one in 
        if path_to_input:
            self.input_path = path_to_input
        else:
            class_dir = os.path.dirname(os.path.abspath(__file__))
            # Builds the full path (e.g., .../utils/assets/logo.png)
            self.input_path = os.path.join(class_dir, "inputs", "input1.jpg")

    def find_in_grid(self, x, y):
        """calculastes which of the qrid squares the object fits best into"""
        pt = np.array([[[x, y]]], dtype=np.float32)
        transformed_pt = cv.perspectiveTransform(pt, self.M)

        trans_x, trans_y = transformed_pt.ravel()

        # start values
        best_col, best_row = 0, 0
        min_dist = float('inf')

        for c in range(self.cols):
            for r in range(self.rows):
                cell_center_x = (c + 0.5) * self.px_per_square
                cell_center_y = (r + 0.5) * self.px_per_square
                
                dist = np.hypot(trans_x - cell_center_x, trans_y - cell_center_y)
                if dist < min_dist:
                    min_dist = dist
                    best_col, best_row = c, r

        return [best_col, best_row]

    def find_rotation_in_grid(self, qr_corners, orientation):
        """Calculates full 0 to 2π rotation (in radians) of the QR code relative to the grid."""
        grid_corners = cv.perspectiveTransform(
            np.asarray(qr_corners, dtype=np.float32).reshape(1, 4, 2), self.M)[0]

        # Fine tilt angle in radians (-π/4 to +π/4 around the nearest 90° snap)
        top_edge = grid_corners[1] - grid_corners[0]
        fine_angle = float(np.arctan2(top_edge[1], top_edge[0]))

        # Coarse 90° (π/2) rotation reported by pyzbar's QR finder patterns
        orientation_offsets = {
            "RIGHT":    0.0,
            "UP":       np.pi / 2,
            "LEFT":     np.pi,
            "DOWN":     3 * np.pi / 2,
        }
        base_angle = orientation_offsets.get(orientation, 0.0)

        # 0.0 = up (y)
        # 1.6 = right (x)
        # 3.1 = down (-y)
        # 4.7 = left (-x)

        return round((base_angle + fine_angle) % (2 * np.pi), self.decimalCount)

    def order_corners_clockwise(self, pts):
        """Ensures corners are always ordered [top-left, top-right, bottom-right, bottom-left]."""
        pts = np.array(pts, dtype=np.float32)
        rect = np.zeros((4, 2), dtype=np.float32)
        s = pts.sum(axis=1)
        rect[0] = pts[np.argmin(s)]   # Top-left
        rect[2] = pts[np.argmax(s)]   # Bottom-right
        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)]  # Top-right
        rect[3] = pts[np.argmax(diff)]  # Bottom-left
        return rect

    @staticmethod
    def find_grid_corners(qr_corners):
        """Find the inward-facing QR vertex for each of the four grid corners."""
        qr_centers = np.array([corners.mean(axis=0) for corners in qr_corners])
        grid_center = qr_centers.mean(axis=0)
        corners_by_position = {}

        for points, center in zip(qr_corners, qr_centers):
            x, y = center
            if x < grid_center[0] and y < grid_center[1]:
                position = "tl"
            elif x > grid_center[0] and y < grid_center[1]:
                position = "tr"
            elif x > grid_center[0] and y > grid_center[1]:
                position = "br"
            elif x < grid_center[0] and y > grid_center[1]:
                position = "bl"
            else:
                continue

            if position in corners_by_position:
                raise ValueError("Could not geometrically sort the grid corners")

            closest_index = np.argmin(np.linalg.norm(points - grid_center, axis=1))
            corners_by_position[position] = points[closest_index]

        positions = ("tl", "tr", "br", "bl")
        if any(position not in corners_by_position for position in positions):
            raise ValueError("Could not geometrically sort the grid corners")

        return np.array(
            [corners_by_position[position] for position in positions],
            dtype=np.float32,
        )

    def find_obsticals(self, robotandend=False, grid_size=[3, 5], image_bytes=None):
        self.grid_size = grid_size
        self.cols, self.rows = self.grid_size
        
        print(f"grid size: {self.grid_size}.")
        if robotandend:
            print("have to find robot and end")

        

        # load in the image
        if image_bytes is None:
            img = cv.imread(self.input_path)
        else:
            img = cv.imdecode(np.frombuffer(image_bytes, dtype=np.uint8), cv.IMREAD_COLOR)
        if img is None:
            raise ValueError("Could not decode image")

        gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
        output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gray.jpg")
        if not cv.imwrite(output_path, gray):
                    raise OSError(f"Could not save gray to {output_path}")

        # find the qr codes in the image
        # retval, decoded_info, points, straight_qrcode = detector.detectAndDecodeMulti(gray)
        detected_qrs = decode(gray)

        # checks if there were found any qr codes if not then stop
        if not detected_qrs:
            raise ValueError("No QR codes detected in the image")

        # how many qr codes found
        print(f"Detected {len(detected_qrs)} QR codes.")

        # lists for Cornors and obstacals
        Cornors = []
        obstacles = []

        robotCords = None
        robotCorners = None
        endCords = None

        #print(decoded_info) # just for testing

        # checks all found qr codes and sorts after which type it is
        for obj in detected_qrs:
            text = obj.data.decode("utf-8").lower().strip()
            if not text:
                continue

            # Convert pyzbar polygon points into a (4, 2) numpy array like OpenCV's format
            raw_pts = [(p.x, p.y) for p in obj.polygon]
            if len(raw_pts) != 4:
                continue  # Skip malformed polygons
            # finds the center of the qr code
            #qr_corners = points[i]
            qr_corners = self.order_corners_clockwise(raw_pts)
            center_x = int(np.mean(qr_corners[:, 0]))
            center_y = int(np.mean(qr_corners[:, 1]))
            center_pt = (center_x, center_y)

            #print(text, center_pt) # just for testing

            # sorts the qr code after if it is a corner, obstacale or the robot
            
            if text == "cor":
                Cornors.append(np.array(qr_corners))

            if text == "obs":
                obstacles.append(center_pt)

            if text == "rob":
                robotCords = center_pt
                robotCorners = qr_corners
                robotOrientation = obj.orientation

            if text == "end":
                endCords = center_pt
                
                


        print(Cornors)
        if len(Cornors) != 4: 
            raise ValueError(f"Expected exactly 4 grid corners, found {len(Cornors)}")

        grid_corners = self.find_grid_corners(Cornors)

        map_width = self.cols * self.px_per_square
        map_height = self.rows * self.px_per_square
        dst_pts = np.array([
            [0, map_height],            # Top-Left Frame Map
            [map_width, map_height],    # Top-Right Frame Map
            [map_width, 0],             # Bottom-Right Frame Map
            [0, 0]                      # Bottom-Left Frame Map
        ], dtype=np.float32)

        self.M = cv.getPerspectiveTransform(grid_corners, dst_pts)


        
        self.obstacles_in_grid = []

        print(f"\n--- Found {len(obstacles)} Obstacles ---")

        #print(obstacles) # just for testing

        for obs in obstacles:
            self.obstacles_in_grid.append(self.find_in_grid(obs[0], obs[1]))
        print(f"\n--- found obstacles at {self.obstacles_in_grid}.")

        if robotandend: # if the robot and the end point has to be found
            if endCords is None:
                raise ValueError("No end QR code found in the image")
            self.end = self.find_in_grid(endCords[0], endCords[1])
            print(f"end at {self.end}")

            if robotCords is None or robotCorners is None:
                raise ValueError("No robot QR code found in the image")
            self.robot = self.find_in_grid(robotCords[0], robotCords[1])
            self.robotRot = self.find_rotation_in_grid(robotCorners, robotOrientation)
            print(f"robot at {self.robot}, rotation relative to grid: {self.robotRot} rad")

        inverse_transform = cv.getPerspectiveTransform(dst_pts, grid_corners)
        grid_image = img.copy()
        cv.polylines(
            grid_image,
            [np.rint(grid_corners).astype(int)],
            True,
            (0, 255, 0),
            2,
        )

        for col in range(1, self.cols):
            x = col * self.px_per_square
            line = np.array([[[x, 0], [x, map_height]]], dtype=np.float32)
            endpoints = cv.perspectiveTransform(line, inverse_transform)[0]
            cv.line(
                grid_image,
                tuple(np.rint(endpoints[0]).astype(int)),
                tuple(np.rint(endpoints[1]).astype(int)),
                (0, 255, 0),
                2,
            )

        for row in range(1, self.rows):
            y = row * self.px_per_square
            line = np.array([[[0, y], [map_width, y]]], dtype=np.float32)
            endpoints = cv.perspectiveTransform(line, inverse_transform)[0]
            cv.line(
                grid_image,
                tuple(np.rint(endpoints[0]).astype(int)),
                tuple(np.rint(endpoints[1]).astype(int)),
                (0, 255, 0),
                2,
            )

        output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "grid_shown.jpg")
        if not cv.imwrite(output_path, grid_image):
            raise OSError(f"Could not save grid outline to {output_path}")


        return
    
    def get_grid_size(self):
        return self.cols, self.rows

    def get_obstacles(self):
        return self.obstacles_in_grid

    def get_robot(self):
        return self.robot

    def get_robot_rot(self):
        return int(self.robotRot * 10**(self.decimalCount))

    def get_end(self):
        return self.end

    