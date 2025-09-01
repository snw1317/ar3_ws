#!/usr/bin/env python3
import rospy
import open3d as o3d
import numpy as np
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError

def depth_callback(data):
    try:
        # Convert ROS Image message to OpenCV image
        bridge = CvBridge()
        cv_image = bridge.imgmsg_to_cv2(data, desired_encoding="passthrough")

        # Define camera intrinsics
        width = 640
        height = 480
        fx = 385.832275390625
        fy = 385.832275390625
        cx = 321.49127197265625
        cy = 237.07115173339844
        camera_intrinsic = o3d.camera.PinholeCameraIntrinsic(width, height, fx, fy, cx, cy)

        # Convert depth image to point cloud
        depth_image = o3d.geometry.Image(cv_image)
        pcd = o3d.geometry.PointCloud.create_from_depth_image(depth_image, camera_intrinsic)

        # Save point cloud as PCD file
        o3d.io.write_point_cloud("/tmp/depth_cloud.pcd", pcd)
        rospy.loginfo("Saved point cloud")

    except CvBridgeError as e:
        rospy.logerr(e)

def depth_to_pcd():
    rospy.init_node('depth_to_pcd', anonymous=True)
    rospy.Subscriber("/camera/depth/image_rect_raw", Image, depth_callback)
    rospy.spin()

if __name__ == '__main__':
    try:
        depth_to_pcd()
    except rospy.ROSInterruptException:
        pass
