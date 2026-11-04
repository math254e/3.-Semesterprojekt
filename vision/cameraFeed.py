import cv2 as cv
import numpy as np


# Initialize the QR detector 
detector = cv.QRCodeDetector()

def find_obsticals(grid_size = [5,5]):
    print(f"grid size: {grid_size}.")

    px_per_square = 120

    # load in the image
    img =  cv.imread('input.jpg')

    # find the qr codes in the image
    retval, decoded_info, points, straight_qrcode = detector.detectAndDecodeMulti(img)

    # checks if there were found any qr codes if not then stop
    if not retval:
        print("No QR codes detected in the image.")
        return

    # how many qr codes found
    print(f"Detected {len(points)} QR codes.")

    # lists for Cornors and obstacals
    Cornors = []
    obstacles = []

    # checks all found qr codes and sorts after which type it is
    for i, text in enumerate(decoded_info):
        if not text: 
            continue  # Skip unreadable QR scans

        # finds the center of the qr code
        qr_corners = points[i]
        center_x = int(np.mean(qr_corners[:, 0]))
        center_y = int(np.mean(qr_corners[:, 1]))
        center_pt = (center_x, center_y)
        
        # sorts the qr code after if it is a corner, obstacale or the robot
        if text.lower().strip() == "cor":
            Cornors.append(center_pt)

        if text.lower().strip() == "obs":
            obstacles.append(center_pt)

        if text.lower().strip() == "rob":
            continue # later to find robot


        if len(Cornors) != 4: 
            print(f"Error: Expected exactly 4 corners, but found {len(Cornors)}.")
            return

        pts = np.array(Cornors)
        grid_center_x = np.mean(pts[:,0])
        grid_center_y = np.mean(pts[:,1])

        # which corner is which
        tl, tr, br, bl = None

        for pt in Cornors:
            x,y = pt
            if x < grid_center_x and y < grid_center_y:
                tl = pt
            elif x > grid_center_x and y < grid_center_y:
                tr = pt
            elif x > grid_center_x and y > grid_center_y:
                br = pt
            elif x < grid_center_x and y > grid_center_y:
                bl = pt 

        # checks if the corners found are 4 different corners
        if None in [tl, tr, br, bl]:
            print("Error: Could not geometrically sort the corners around the grid center.")
            return


        # find the correct gird
        src_pts = np.array([tl, tr, br, bl], dtype=np.float32)
        cols, rows = grid_size

        map_width = cols * px_per_square
        map_height = rows * px_per_square
        dst_pts = np.array([
            [0,0],                   # Top-Left Frame Map
            [map_width, 0],           # Top-Right Frame Map
            [map_width, map_height],    # Bottom-Right Frame Map
            [0, map_height]            # Bottom-Left Frame Map
        ], dtype=np.float32)

        M = cv.getPerspectiveTransform(src_pts, dst_pts)



        obstacles_in_grid = []

        print(f"\n--- Found {len(obstacles)} Obstacles ---")
        for obs in obstacles:
            pt = np.array([[[obs['img_pt'], obs['img_pt']]]], dtype=np.float32)
            transformed_pt = cv.perspectiveTransform(pt, M)
            trans_x, trans_y = transformed_pt, transformed_pt
            
            best_col, best_row = 0, 0
            min_dist = float('inf')

            for c in range(cols):
                for r in range(rows):
                    cell_center_x = (c + 0.5) * px_per_square
                    cell_center_y = (r + 0.5) * px_per_square
                    
                    dist = np.hypot(trans_x - cell_center_x, trans_y - cell_center_y)
                    if dist < min_dist:
                        min_dist = dist
                        best_col, best_row = c, r

            obstacles_in_grid.append(best_col,best_row)
        print(f"\n found obstacles at {obstacles_in_grid}.")
        return obstacles_in_grid

            
find_obsticals()


        
        


