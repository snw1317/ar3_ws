#!/usr/bin/env python3

import rospy
from sensor_msgs.msg import Image
from geometry_msgs.msg import Point
import cv2
import numpy as np
from cv_bridge import CvBridge

class BlockIdentifier:
    def __init__(self):
        self.bridge = CvBridge()
        self.image_sub = rospy.Subscriber("/camera/color/image_raw", Image, self.image_callback)
        self.black_point_pub = rospy.Publisher("/black_block_position", Point, queue_size=10)
        self.blue_point_pub = rospy.Publisher("/blue_block_position", Point, queue_size=10)  # New publisher for blue block

    def image_callback(self, data):
        # Convert ROS Image message to OpenCV image
        cv_image = self.bridge.imgmsg_to_cv2(data, "bgr8")

        # For Black Block
        gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
        _, black_mask = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY_INV)
        
        # For Blue Block
        hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
        lower_blue = np.array([100,50,50])
        upper_blue = np.array([140,255,255])
        blue_mask = cv2.inRange(hsv, lower_blue, upper_blue)

        self.detect_and_publish(black_mask, self.black_point_pub)
        self.detect_and_publish(blue_mask, self.blue_point_pub)

    def detect_and_publish(self, mask, publisher):
        # Morphological operations to reduce noise
        kernel = np.ones((5,5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        # Find the biggest contour assuming it's the block
        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            c = max(contours, key=cv2.contourArea)
            M = cv2.moments(c)
            if M['m00'] != 0:  # Check to avoid division by zero
                cx = int(M['m10']/M['m00'])
                cy = int(M['m01']/M['m00'])
                # Publish the coordinates
                publisher.publish(Point(cx, cy, 0))

if __name__ == '__main__':
    rospy.init_node('block_identifier')
    identifier = BlockIdentifier()
    rospy.spin()
