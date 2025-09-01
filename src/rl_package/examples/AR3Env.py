# AR3 ROS Env prototype (archived)
import numpy as np
import rospy
from std_msgs.msg import Float64
from sensor_msgs.msg import JointState
import geometry_msgs.msg


class AR3Env():
    def __init__(self):
        print('Entered Ar3 Env')
        self.joint_states_sub = rospy.Subscriber('/joint_states', JointState, self.joints_callback)
        self.joints = JointState()
        self.controllers_list = ['joint_state_controller','position_controllers','fake_controller_joint_states']
        print('Entered AR3 Env END')

    def joints_callback(self, data):
        self.joints = data

    def get_joints(self):
        return self.joints

    def set_trajectory_ee(self, action):
        ee_pose = geometry_msgs.msg.Pose()
        ee_pose.position.x = action[0]
        ee_pose.position.y = action[1]
        ee_pose.position.z = action[2]
        ee_pose.orientation.x = 0.0
        ee_pose.orientation.y = 0.0
        ee_pose.orientation.z = 0.0
        ee_pose.orientation.w = 1.0
        return True

    def set_trajectory_joints(self, initial_qpos):
        pass

