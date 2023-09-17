#!/usr/bin/env python3  
import rospy
import tf

def publish_transform():
    rospy.init_node("transform_publisher")
    br = tf.TransformBroadcaster()
    rate = rospy.Rate(10)
    
    while not rospy.is_shutdown():
        br.sendTransform((0, -0.6, 0),
                         tf.transformations.quaternion_from_euler(0, 0, 0),
                         rospy.Time.now(),
                         "target_frame",
                         "world")
        rate.sleep()

if __name__ == '__main__':
    try:
        publish_transform()
    except rospy.ROSInterruptException:
        pass