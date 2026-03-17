#!/usr/bin/env python3

import math

import rospy
from sensor_msgs.msg import LaserScan


class ScanSanitizer(object):
    def __init__(self):
        self._input_topic = rospy.get_param("~input_topic", "/scan")
        self._target_frame = rospy.get_param("~target_frame", "")
        self._replace_invalid_with = rospy.get_param("~replace_invalid_with", "range_max")
        self._min_range = rospy.get_param("~min_range_override", 0.0)
        self._max_range = rospy.get_param("~max_range_override", 0.0)
        self._output_topic = rospy.get_param("~output_topic", "scan_slam")

        self._publisher = rospy.Publisher(self._output_topic, LaserScan, queue_size=10)
        self._subscriber = rospy.Subscriber(self._input_topic, LaserScan, self._handle_scan, queue_size=10)

    def _sanitize_range(self, value, min_range, max_range):
        if math.isfinite(value) and min_range <= value <= max_range:
            return value

        if self._replace_invalid_with == "range_min":
            return min_range
        if self._replace_invalid_with == "midpoint":
            return 0.5 * (min_range + max_range)
        return max_range

    def _sanitize_echoes(self, values, min_range, max_range):
        if not values:
            return values
        return [self._sanitize_range(value, min_range, max_range) for value in values]

    def _handle_scan(self, scan):
        clean_scan = LaserScan()
        clean_scan.header = scan.header
        if self._target_frame:
            clean_scan.header.frame_id = self._target_frame

        clean_scan.angle_min = scan.angle_min
        clean_scan.angle_max = scan.angle_max
        clean_scan.angle_increment = scan.angle_increment
        clean_scan.time_increment = scan.time_increment
        clean_scan.scan_time = scan.scan_time

        min_range = self._min_range if self._min_range > 0.0 else scan.range_min
        max_range = self._max_range if self._max_range > 0.0 else scan.range_max
        clean_scan.range_min = min_range
        clean_scan.range_max = max_range

        clean_scan.ranges = self._sanitize_echoes(scan.ranges, min_range, max_range)
        clean_scan.intensities = list(scan.intensities)

        self._publisher.publish(clean_scan)


if __name__ == "__main__":
    rospy.init_node("scan_sanitizer")
    ScanSanitizer()
    rospy.loginfo("scan_sanitizer is republishing /scan for SLAM")
    rospy.spin()
